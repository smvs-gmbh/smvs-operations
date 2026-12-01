"""Read-only OBP/MAH relationships with source-labelled contacts, never CRM writes."""

import re
from urllib.parse import quote

from sqlalchemy import select

from app.domain.models import (
    CRMMah,
    CurrentPublication,
    ProductReferenceMatch,
    ProductSourceRecord,
    SAIHolder,
)
from app.domain.obp_reports.service import LABELS, current
from app.portal.queries import base_query


def contacts(row, kind):
    fields = (
        [
            (
                "[OBP SPOC First name]",
                "[OBP SPOC Last Name]",
                "[OBP SPOC Email]",
                "[OBP SPOC Number]",
            ),
            (
                "[OBP SPOC A First Name]",
                "[OBP SPOC A Last Name]",
                "[OBP SPOC A Email]",
                "[OBP SPOC A Number]",
            ),
        ]
        if kind == "pmd_ch"
        else [
            ("[SPOC first name]", "[SPOC last name]", "[SPOC email]", "[SPOC number]"),
            (
                "[SPOC A first name]",
                "[SPOC A last name]",
                "[SPOC A email]",
                "[SPOC A number]",
            ),
        ]
    )
    result = []
    for role, keys in zip(["SPOC", "SPOC assistant"], fields, strict=True):
        first, last, email, phone = [row[k].strip() for k in keys]
        if not any([first, last, email, phone]):
            continue
        safe = bool(
            re.fullmatch(
                r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email
            )
        )
        result.append(
            {
                "role": role,
                "name": " ".join(v for v in [first, last] if v),
                "email": email,
                "phone": phone,
                "mailto": quote(email, safe="@.") if safe else None,
            }
        )
    return result


def build(snapshots):
    entries = {}
    mahs = {}
    for kind, snapshot in snapshots.items():
        for row in snapshot.data["rows"]:
            oid = row["[OBP ID]" if kind == "pmd_ch" else "[OBP ORG ID]"].strip()
            cp = row.get("[OBP CP]", "").strip()
            key = "org:" + oid if oid else "cp:" + cp
            entry = entries.setdefault(
                key,
                {
                    "key": key,
                    "obp_id": oid,
                    "name": row["[OBP Name]"],
                    "names": set(),
                    "cp_numbers": set(),
                    "sources": set(),
                    "mahs": {},
                    "contacts": [],
                    "contact_keys": set(),
                    "portal_rows": [],
                },
            )
            entry["names"].add(row["[OBP Name]"])
            entry["sources"].add(kind)
            if cp:
                entry["cp_numbers"].add(cp)
            if kind == "portal":
                entry["portal_rows"].append(row)
            for contact in contacts(row, kind):
                ckey = (
                    kind,
                    contact["role"],
                    contact["name"],
                    contact["email"],
                    contact["phone"],
                )
                if ckey not in entry["contact_keys"]:
                    entry["contacts"].append(
                        {
                            **contact,
                            "source": LABELS[kind],
                            "report_month": snapshot.report_month,
                        }
                    )
                    entry["contact_keys"].add(ckey)
            if kind == "pmd_ch":
                # Prefer the displayed name from the CH report; keep all reported aliases.
                entry["name"] = row["[OBP Name]"]
                mid = row["[EMVS MAH ID]"].strip()
                mah = mahs.setdefault(
                    mid, {"id": mid, "names": set(), "countries": set(), "obps": set()}
                )
                mah["names"].add(row["[MAH Name]"])
                mah["countries"].add(row["[MAH Country Code]"])
                mah["obps"].add(key)
                entry["mahs"][mid] = mah
    for entry in entries.values():
        entry["search"] = " ".join(
            [
                entry["name"],
                entry["obp_id"],
                *entry["names"],
                *entry["cp_numbers"],
                *[n for mah in entry["mahs"].values() for n in mah["names"]],
                *[c[k] for c in entry["contacts"] for k in ["name", "email"]],
            ]
        ).casefold()
    return entries, mahs


def context(session):
    snapshots = current(session)
    entries, mahs = build(snapshots)
    return {
        "snapshots": snapshots,
        "entries": entries,
        "mahs": mahs,
        "report_labels": LABELS,
        "active": "obps",
        "title": "OBPs",
        "mixed_months": len({s.report_month for s in snapshots.values()}) > 1,
    }


def related_scope(session, *, product_id=None, mah_id=None):
    """Source identifiers and validated SAI/GLN product links only, no fuzzy joins."""
    publication = session.get(CurrentPublication, "product-batch")
    if not publication:
        return set(), "No current product snapshot is available."
    if product_id is not None:
        p = session.get(ProductSourceRecord, product_id)
        if (
            not p
            or p.source_namespace != publication.source_namespace
            or not p.is_observed
            or p.last_mapping_run_id != publication.mapping_run_id
        ):
            return set(), "The product is not in the current snapshot."
        oid = str(p.evidence.get("OBP Id") or "").strip()
        return (
            {oid} if oid else set(),
            f"NMVS product {p.source_code} · reported OBP ID {oid or 'not supplied'}.",
        )
    mah = session.get(CRMMah, mah_id)
    if not mah or mah.archived_at or not mah.gln:
        return set(), "A current MAH and GLN are required for this product-based view."
    matches = list(
        session.scalars(
            select(CRMMah.id).where(CRMMah.gln == mah.gln, CRMMah.archived_at.is_(None))
        )
    )
    if len(matches) != 1:
        return set(), "The CRM GLN is ambiguous. Review the MAH association first."
    ids = set()
    for oid in session.scalars(
        base_query(publication)
        .with_only_columns(ProductSourceRecord.evidence["OBP Id"].as_string())
        .where(
            ProductReferenceMatch.match_status == "matched_sai",
            SAIHolder.gln == mah.gln,
        )
        .distinct()
    ):
        if oid:
            ids.add(str(oid).strip())
    return (
        ids,
        f"{mah.name} · GLN {mah.gln} · OBPs observed on current SAI-matched products.",
    )
