"""Manual source records and explicit, retained annual-fee calculations."""

import hashlib
import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from sqlalchemy import select
from app.core.db.models import StagingRow
from app.domain.crm.declaration_fees import DEFAULT_BASE_FEE, SALES_FEES, calculate_fees
from app.domain.models import CRMMah, CRMSelfDeclaration
from app.integration.artifacts.storage import utcnow

TARIFF = "smvs-annual-fees-v1"


def source_values(session, declaration):
    if declaration.source_row_id:
        row = session.get(StagingRow, declaration.source_row_id)
        return dict(row.raw_row_json) if row else {}
    return dict((declaration.local_data or {}).get("entry", {}))


def actor(request):
    user = getattr(request.state, "portal_user", None)
    return getattr(user, "email", None) or "Local development operator"


def parse_entry(data):
    year, packs = data.get("data_year", ""), data.get("packs", "")
    if not re.fullmatch(r"[0-9]{4}", year) or not 1900 <= int(year) <= utcnow().year:
        raise ValueError("Choose a current or previous data year.")
    if not re.fullmatch(r"[0-9]{1,12}", packs):
        raise ValueError("Enter a whole, non-negative RX pack count of up to 12 digits.")
    group = data.get("sales_group", "")
    if group not in SALES_FEES:
        raise ValueError("Choose a known RX sales group.")
    received = data.get("received_on", "").strip()
    if received:
        try:
            parsed = date.fromisoformat(received)
        except ValueError:
            raise ValueError("Enter a valid received date.") from None
        if parsed.isoformat() != received or parsed > utcnow().date():
            raise ValueError("Enter a current or previous received date in YYYY-MM-DD format.")
    po, reference = data.get("po_number", "").strip(), data.get("reference", "").strip()
    if len(po) > 100 or len(reference) > 1000:
        raise ValueError("Use at most 100 characters for the PO number and 1,000 for the source reference.")
    return int(year), int(packs), {
        "RX sales group": group, "Base fee amount": str(DEFAULT_BASE_FEE),
        "Purchase Order Number": po, "Received on": received, "Source reference": reference,
    }


def save_entry(session, data, by, *, declaration=None):
    identifier = data.get("mah_id", "")
    if not re.fullmatch(r"[0-9]{1,10}", identifier):
        raise ValueError("Choose an active MAH.")
    mah = session.get(CRMMah, int(identifier), with_for_update=True)
    if not mah or mah.archived_at:
        raise ValueError("Choose an active MAH.")
    year, packs, entry = parse_entry(data)
    duplicate = select(CRMSelfDeclaration.id).where(
        CRMSelfDeclaration.mah_id == mah.id, CRMSelfDeclaration.declaration_year == year,
    )
    if declaration:
        duplicate = duplicate.where(CRMSelfDeclaration.id != declaration.id)
    if session.scalar(duplicate.with_for_update()):
        raise ValueError("A self-declaration already exists for this MAH and data year. Open that record instead.")
    timestamp = utcnow().isoformat() + "Z"
    if declaration is None:
        declaration = CRMSelfDeclaration(source_key=hashlib.sha256(uuid4().bytes).hexdigest())
        session.add(declaration)
        local = {"created_at": timestamp, "created_by": by, "history": []}
    else:
        local = dict(declaration.local_data or {})
        if declaration.source_row_id or "entry" not in local:
            raise ValueError("Imported source values cannot be edited as a manual declaration.")
        local["history"] = [*local.get("history", []), {
            "event": "entry_updated", "at": timestamp, "by": by,
            "previous_entry": local["entry"], "previous_mah_id": declaration.mah_id,
            "previous_year": declaration.declaration_year, "previous_packs": declaration.packs_sold,
        }]
    declaration.mah_id = mah.id
    declaration.source_mah_name = mah.name
    declaration.record_label = f"{mah.name[:240]} · {year}"
    declaration.declaration_year = year
    declaration.packs_sold = packs
    declaration.status = "Selfdeclaration received"
    local["entry"] = entry
    # Keep previous snapshots in history; require an explicit new calculation.
    local.pop("calculation", None)
    declaration.local_data = local
    return declaration


def calculate(session, declaration, by):
    source = source_values(session, declaration)
    base = str(source.get("Base fee amount") or "").strip()
    try:
        fees = calculate_fees(declaration.packs_sold, str(source.get("RX sales group") or "").strip(),
                              Decimal(base.replace(",", ".")) if base else DEFAULT_BASE_FEE)
    except (ValueError, InvalidOperation, TypeError, AttributeError):
        raise ValueError("A valid RX pack count, sales group and base fee are required before calculation.") from None
    inputs = {"mah_id": declaration.mah_id, "data_year": declaration.declaration_year,
              "packs": declaration.packs_sold, "sales_group": source["RX sales group"],
              "base_fee": str(fees.base_amount), "tariff": TARIFF}
    fingerprint = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    local = dict(declaration.local_data or {})
    if local.get("calculation", {}).get("fingerprint") == fingerprint:
        return
    result = {**inputs, "fingerprint": fingerprint, "invoice_year": declaration.declaration_year + 1,
              "at": utcnow().isoformat() + "Z", "by": by, "currency": "CHF",
              "quantity_group": fees.quantity_group, "quantity_amount": str(fees.quantity_amount),
              "sales_amount": str(fees.sales_amount), "total": str(fees.total)}
    local["calculation"] = result
    local["history"] = [*local.get("history", []), {"event": "fee_calculated", **result}]
    declaration.local_data = local
