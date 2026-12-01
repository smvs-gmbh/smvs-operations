"""Current product-to-OBP and SAI/GLN-to-agreement evidence; no inferred contracts."""

import hashlib
import json
from collections import Counter, defaultdict

from sqlalchemy import select

from app.domain.models import CRMAgreement, CRMAgreementMAH, CRMMah, CurrentPublication
from app.domain.obp_reports.directory import context as obp_context
from app.portal.queries import base_query

STATUSES = {
    "signed": "Signed agreement linked",
    "no_signed": "No signed agreement linked",
    "review": "Assignment to review",
}


def report(session):
    publication = session.get(CurrentPublication, "product-batch")
    references = obp_context(session)
    result = {
        **references,
        "publication": publication,
        "groups": [],
        "statuses": STATUSES,
    }
    if not publication:
        return result
    crm = defaultdict(list)
    for mah in session.scalars(select(CRMMah).where(CRMMah.archived_at.is_(None))):
        if mah.gln:
            crm[mah.gln].append(mah)
    agreements = defaultdict(list)
    for mah_id, agreement in session.execute(
        select(CRMAgreementMAH.mah_id, CRMAgreement).join(CRMAgreement)
    ):
        agreements[mah_id].append(agreement)
    pmd = references["snapshots"].get("pmd_ch")
    listed = (
        {(r["[OBP ID]"].strip(), r["[EMVS MAH ID]"].strip()) for r in pmd.data["rows"]}
        if pmd
        else set()
    )
    groups = {}
    for source, product, match, package, preparation, holder in session.execute(
        base_query(publication)
    ):
        evidence = source.evidence or {}
        oid = str(evidence.get("OBP Id") or "").strip()
        mid = str(evidence.get("EMVS MAH Id") or "").strip()
        matched = bool(match and match.match_status == "matched_sai" and holder)
        gln = holder.gln if matched else None
        candidates = crm.get(gln, []) if gln else []
        mah = candidates[0] if len(candidates) == 1 else None
        linked = sorted(agreements[mah.id], key=lambda a: a.contract_id) if mah else []
        reason = (
            "OBP ID not supplied"
            if not oid
            else "EMVS MAH ID not supplied"
            if not mid
            else "No unique SAI holder match"
            if not matched
            else "SAI holder GLN not supplied"
            if not gln
            else "No current CRM MAH with this GLN"
            if not candidates
            else "Multiple current CRM MAHs with this GLN"
            if len(candidates) != 1
            else ""
        )
        status = (
            "review"
            if reason
            else "signed"
            if any(a.status == "Signed" for a in linked)
            else "no_signed"
        )
        identity = (oid, mid, holder.id if matched else None, status, reason)
        key = hashlib.sha256(json.dumps(identity).encode()).hexdigest()
        if key not in groups:
            entry = references["entries"].get("org:" + oid)
            groups[key] = {
                "key": key,
                "obp_id": oid,
                "obp_names": set(),
                "obp_key": entry["key"] if entry else None,
                "emvs_mah_id": mid,
                "holder": holder.company_name if matched else None,
                "gln": gln,
                "mah": mah,
                "agreements": linked,
                "status": status,
                "reason": reason,
                "pmd_listed": (oid, mid) in listed if pmd else None,
                "products": [],
            }
        group = groups[key]
        group["obp_names"].add(str(evidence.get("OBP Name") or "").strip())
        group["products"].append(
            {
                "id": source.id,
                "code": source.source_code,
                "scheme": source.code_scheme,
                "name": preparation.preparation_name
                if matched and preparation
                else None,
                "state": source.product_state,
            }
        )
    for group in groups.values():
        group["obp_name"] = (
            " / ".join(sorted(n for n in group["obp_names"] if n)) or "Not supplied"
        )
        group["search"] = " ".join(
            [
                group["obp_name"],
                group["obp_id"],
                group["emvs_mah_id"],
                group["holder"] or "",
                group["gln"] or "",
                group["mah"].name if group["mah"] else "",
                *[p["code"] + " " + (p["name"] or "") for p in group["products"]],
            ]
        ).casefold()
        group["products"].sort(key=lambda p: (p["code"], p["id"]))
    result["groups"] = sorted(
        groups.values(),
        key=lambda g: (
            g["obp_name"].casefold(),
            (g["holder"] or "").casefold(),
            g["key"],
        ),
    )
    result["counts"] = Counter(g["status"] for g in result["groups"])
    result["product_count"] = sum(len(g["products"]) for g in result["groups"])
    return result
