"""Separate staff-only OBP directory and administrator-confirmed report upload."""

import json
from urllib.parse import quote, urlsplit

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from starlette.concurrency import run_in_threadpool

from app.domain.obp_reports import directory, service
from app.portal.routes import DbSession, templates

router = APIRouter()
MAX_BODY = 6 * 1024 * 1024


def actor(request, *, importing=False):
    user = getattr(request.state, "portal_user", None)
    if getattr(request.state, "portal_auth_enabled", False):
        if not user or not (user.is_admin if importing else user.is_nmvo):
            raise HTTPException(403, "Use an authorised Operations account.")
        return "portal_user:" + str(user.id)
    if (
        request.url.hostname not in {"localhost", "127.0.0.1", "::1"}
        or not request.client
        or request.client.host not in {"127.0.0.1", "::1"}
    ):
        raise HTTPException(403, "The local preview is available on loopback only.")
    return "development-loopback"


def mutation(request):
    who = actor(request, importing=True)
    origin = urlsplit(str(request.url))
    if request.headers.get("origin") != f"{origin.scheme}://{origin.netloc}":
        raise HTTPException(403, "Use the OBP report import page.")
    return who


@router.get("/obps", include_in_schema=False)
def obps(
    request: Request,
    session: DbSession,
    q: str = Query("", max_length=150),
    view: str = Query("ch", pattern="^(ch|portal|mahs)$"),
    product_id: int | None = Query(None, ge=1),
    mah_id: int | None = Query(None, ge=1),
):
    actor(request)
    if product_id and mah_id:
        raise HTTPException(422, "Choose a product or a MAH context.")
    ctx = directory.context(session)
    entries = ctx["entries"]
    scope_note = ""
    scope_ids = None
    if product_id or mah_id:
        scope_ids, scope_note = directory.related_scope(
            session, product_id=product_id, mah_id=mah_id
        )
    if view == "mahs":
        rows = [
            m
            for m in ctx["mahs"].values()
            if not q
            or q.casefold()
            in " ".join([m["id"], *m["names"], *m["countries"]]).casefold()
        ]
        if scope_ids is not None:
            rows = [
                m
                for m in rows
                if any(entries[k]["obp_id"] in scope_ids for k in m["obps"])
            ]
        rows.sort(key=lambda m: min(m["names"]).casefold())
    else:
        rows = [
            e
            for e in entries.values()
            if ("pmd_ch" if view == "ch" else "portal") in e["sources"]
            and (not q or q.casefold() in e["search"])
            and (scope_ids is None or e["obp_id"] in scope_ids)
        ]
        rows.sort(key=lambda e: (e["name"].casefold(), e["key"]))
    return templates.TemplateResponse(
        request=request,
        name="obps.html",
        context={
            **ctx,
            "rows": rows,
            "view": view,
            "q": q,
            "scope_note": scope_note,
            "product_id": product_id,
            "mah_id": mah_id,
        },
    )


@router.get("/obps/{key}", include_in_schema=False)
def obp_detail(request: Request, key: str, session: DbSession):
    actor(request)
    ctx = directory.context(session)
    entry = ctx["entries"].get(key)
    if not entry:
        raise HTTPException(404, "OBP not found in the current reports.")
    return templates.TemplateResponse(
        request=request,
        name="obp_detail.html",
        context={**ctx, "entry": entry, "title": entry["name"]},
    )


@router.get("/imports/obp-reports", include_in_schema=False)
def upload(request: Request, session: DbSession):
    actor(request, importing=True)
    return templates.TemplateResponse(
        request=request,
        name="obp_import.html",
        context={
            "active": "imports",
            "title": "EMVO MAH reports",
            "snapshots": service.current(session),
            "report_labels": service.LABELS,
        },
    )


@router.post("/imports/obp-reports/preview", include_in_schema=False)
async def preview_upload(request: Request, session: DbSession):
    who = mutation(request)
    if request.headers.get("content-type", "").split(";")[0] != "application/json":
        raise HTTPException(415, "Use the CSV upload control.")
    content = bytearray()
    async for chunk in request.stream():
        content.extend(chunk)
        if len(content) > MAX_BODY:
            raise HTTPException(413, "Choose at most two CSV files of 2 MiB each.")
    try:
        value = json.loads(content)
        if not isinstance(value, dict) or set(value) != {"report_month", "files"}:
            raise service.ReportError("Choose a reporting month and CSV files.")
        token = await run_in_threadpool(
            service.make_draft, session, who, value["report_month"], value["files"]
        )
    except (ValueError, TypeError) as exc:
        session.rollback()
        raise HTTPException(
            422,
            str(exc)
            if isinstance(exc, service.ReportError)
            else "Invalid upload request.",
        ) from None
    return JSONResponse(
        {"preview_url": "/imports/obp-reports/preview/" + token},
        headers={"Cache-Control": "no-store"},
    )


@router.get("/imports/obp-reports/preview/{token}", include_in_schema=False)
def preview(request: Request, token: str, session: DbSession):
    who = actor(request, importing=True)
    try:
        draft = service.draft(session, token, who)
    except service.ReportError as exc:
        raise HTTPException(404, str(exc)) from None
    return templates.TemplateResponse(
        request=request,
        name="obp_import_preview.html",
        context={
            "active": "imports",
            "title": "Review EMVO report import",
            "preview": draft,
            "token": token,
            "report_labels": service.LABELS,
            "snapshots": service.current(session),
        },
    )


@router.post("/imports/obp-reports/preview/{token}/confirm", include_in_schema=False)
async def confirm(request: Request, token: str, session: DbSession):
    who = mutation(request)
    if (
        request.headers.get("content-type", "").split(";")[0]
        != "application/x-www-form-urlencoded"
    ):
        raise HTTPException(415, "Use the preview confirmation form.")
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > 100:
            raise HTTPException(413, "Invalid confirmation.")
    if bytes(body) != b"confirm=yes":
        raise HTTPException(422, "Confirm replacement of the current snapshots.")
    try:
        await run_in_threadpool(service.publish, session, token, who)
    except service.ReportError as exc:
        session.rollback()
        raise HTTPException(409, str(exc)) from None
    return RedirectResponse("/imports/obp-reports?notice=imported", 303)


@router.get("/imports/obp-reports/source/{kind}", include_in_schema=False)
def source(request: Request, kind: str, session: DbSession):
    actor(request, importing=True)
    snapshot = service.current(session).get(kind)
    if not snapshot:
        raise HTTPException(404, "No current report of this type.")
    return Response(
        snapshot.source_bytes,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": "attachment; filename*=UTF-8''"
            + quote(snapshot.filename, safe=""),
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.post("/imports/obp-reports/preview/{token}/cancel", include_in_schema=False)
def cancel(request: Request, token: str, session: DbSession):
    who = mutation(request)
    try:
        preview = service.draft(session, token, who, lock=True)
    except service.ReportError as exc:
        raise HTTPException(404, str(exc)) from None
    session.delete(preview)
    session.commit()
    return RedirectResponse("/imports/obp-reports", 303)
