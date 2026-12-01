"""Internal, read-only OBP/product/SMVS agreement report."""

from fastapi import APIRouter, HTTPException, Query, Request

from app.domain.obp_reports.contracts import report
from app.portal.obp_routes import actor
from app.portal.routes import DbSession, templates

router = APIRouter()


@router.get("/reports/obp-contracts", include_in_schema=False)
def obp_contracts(
    request: Request,
    session: DbSession,
    q: str = Query("", max_length=150),
    status: str = Query("all", pattern="^(all|signed|no_signed|review)$"),
    detail: str = Query("", pattern="^([a-f0-9]{64})?$"),
):
    actor(request)
    ctx = report(session)
    groups = [
        g
        for g in ctx["groups"]
        if (status == "all" or g["status"] == status)
        and (not q or q.casefold() in g["search"])
    ]
    selected = next((g for g in groups if g["key"] == detail), None)
    if detail and selected is None:
        raise HTTPException(
            404, "This assignment is not in the current report selection."
        )
    return templates.TemplateResponse(
        request=request,
        name="obp_contract_report.html",
        context={
            **ctx,
            "title": "OBP & SMVS agreements",
            "active": "obp_contract_report",
            "rows": groups,
            "q": q,
            "status": status,
            "selected": selected,
        },
    )
