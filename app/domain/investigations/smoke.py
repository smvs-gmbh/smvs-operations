"""Explicit, isolated production smoke data; never an SAI/NMVS publication."""

from sqlalchemy import select

from app.domain.mapping import key
from app.domain.models import CRMMah, ProductSourceRecord

NAMESPACE = "smvs-production-smoke-20261128"
MARKER = "synthetic_smoke"


def is_record(record):
    return (
        record.source_namespace == NAMESPACE
        and (record.evidence or {}).get(MARKER) is True
    )


def is_organisation(crm):
    return (
        (crm.profile or {}).get(MARKER) is True
        and (crm.profile or {}).get("smoke_namespace") == NAMESPACE
        and (
            getattr(crm, "airtable_id", None)
            or (crm.profile or {}).get("smoke_key", "")
        )
        in {"prod-smoke:mah:v1", "prod-smoke:end-user:v1"}
    )


def product(session, record):
    if not is_record(record) or record.product_code_scheme != "SMOKE":
        return None
    row = session.scalar(
        select(ProductSourceRecord).where(
            ProductSourceRecord.source_key
            == key(NAMESPACE, "SMOKE", record.product_code),
            ProductSourceRecord.source_namespace == NAMESPACE,
            ProductSourceRecord.code_scheme == "SMOKE",
            ProductSourceRecord.is_observed == 1,
        )
    )
    if not row or (row.evidence or {}).get(MARKER) is not True:
        return None
    mah = session.get(CRMMah, row.evidence.get("smoke_mah_id"))
    if not mah or mah.archived_at or not is_organisation(mah):
        return None
    return row, mah
