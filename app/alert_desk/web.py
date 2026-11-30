"""Stateless local browser gateway for SMVS Alert Desk."""

import base64
import json
import logging
import os
import re
import ssl
import time
from collections import OrderedDict, deque
from hashlib import sha256
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    RedirectResponse,
    Response,
)
from fastapi.templating import Jinja2Templates

from app.alert_desk.attachment_schema import MAX_JSON, Upload
from app.alert_desk.schema import (
    CAPA,
    COMPARISON,
    FINDINGS,
    OWN_SIDE,
    PRIVATE_ORIGIN,
    PUBLIC_ORIGIN,
    Capability,
    Findings,
    LoginCommand,
    MailboxCode,
)
from app.connect.protocol import PRIVATE_HEADERS as CONNECT_PRIVATE_HEADERS
from app.connect.protocol import bounded_json, json_object
from app.site import configure_templates

PRIVATE_HEADERS = {
    **CONNECT_PRIVATE_HEADERS,
    "Content-Security-Policy": CONNECT_PRIVATE_HEADERS["Content-Security-Policy"] + "; img-src 'self' blob:",
}

ASSETS = Path(__file__).parent
BRAND_FILES = {"smvs-alert-desk-wide.png", "smvs-alert-desk-narrow.png"}
DESIGN_ASSETS = ASSETS.parent / "connect_preview" / "assets"
ACCESS_COOKIE = "alert_desk_access"
CHALLENGE_COOKIE = "alert_desk_mailbox_check"
LOGIN_COOKIE = "alert_desk_login_challenge"
CONTEXT_COOKIE = "alert_desk_login_context"
RETURN_COOKIE = "alert_desk_login_return"
SCAN_COOKIE = "alert_desk_scan_return"
DESIGN_STYLES = {"focused.css", "compact.css", "columns.css"}
templates = Jinja2Templates(directory=str(ASSETS))

configure_templates(templates, "/alerts/site-footer.css")


def template_context(request, case, *, my_cases_url="/alerts"):
    # Build internal destinations; never accept a caller-supplied return URL.
    context = case.get("draft_context", "")
    if len(context) != 64 or any(c not in "0123456789abcdef" for c in context):
        raise HTTPException(503, "Verified draft context is unavailable. Reload the case.")
    path = request.url.path.removesuffix("/templates")
    query = urlencode({k: request.query_params[k][:100] for k in ("view", "finding", "q", "before") if k in request.query_params})
    suffix = "?" + query if query else ""
    return {
        "library_url": path + "/templates" + suffix,
        "case_url": path + suffix,
        "my_cases_url": my_cases_url + suffix if my_cases_url == "/alerts" else my_cases_url,
        "template_api": path + "/comment-templates",
        "draft_key": "alert-desk-template-draft:" + context + ":" + str(case["publication"]),
        "draft_revision": sha256(json.dumps({k: case.get(k) for k in ("basis", "latest", "progress", "batch_revision")}, sort_keys=True).encode()).hexdigest(),
    }


def render_template_library(request, case, *, assets="/alerts", my_cases_url="/alerts"):
    return templates.TemplateResponse(request=request, name="comment_templates.html", context={
        "case": case, "assets": assets, "library_active": True,
        "create_from_draft": request.query_params.get("create") == "1",
        "from_case_list": request.query_params.get("return") == "cases",
        **template_context(request, case, my_cases_url=my_cases_url),
    })


def render_case(
    request,
    case,
    *,
    message="",
    preview=False,
    assets="/alerts",
    organisation_case=False,
    status_code=200,
    back_url="/alerts",
    findings_url=None,
    back_label="My cases",
):
    return templates.TemplateResponse(
        request=request,
        name="case.html",
        status_code=status_code,
        context={
            "case": case,
            **(template_context(request, case, my_cases_url=back_url)
               if case and organisation_case and not preview else {}),
            "message": message,
            "key": uuid4(),
            "comparison": COMPARISON,
            "findings": FINDINGS,
            "own_side": OWN_SIDE,
            "capa": CAPA,
            "preview": preview,
            "assets": assets,
            "organisation_case": organisation_case,
            "back_url": back_url,
            "back_label": back_label,
            "findings_url": findings_url,
        },
    )


def create_app(secret, *, transport=None, public_origin=PUBLIC_ORIGIN, private_origin=PRIVATE_ORIGIN,
               configuration=None):
    from app.alert_desk.settings import AlertDeskSettings

    origins = configuration or AlertDeskSettings(
        alert_desk_public_origin=public_origin,
        alert_desk_private_origin=private_origin,
    )
    public_origin = origins.alert_desk_public_origin
    private_origin = origins.alert_desk_private_origin
    if origins.environment == "production":
        origins.require_enabled()
    tls = (ssl.create_default_context(cafile=origins.alert_desk_private_ca)
           if private_origin.startswith("https://") else True)
    for name in ("httpx", "httpcore", *list(logging.Logger.manager.loggerDict)):
        if name in {"httpx", "httpcore"} or name.startswith("httpcore."):
            logging.getLogger(name).setLevel(logging.WARNING)
    if len(secret) < 32:
        raise ValueError(
            "Set a dedicated Alert Desk pilot secret of at least 32 characters."
        )
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.alert_desk_test = origins.environment == "test"
    recent_commands = OrderedDict()

    @app.middleware("http")
    async def protect(request, call_next):
        if (
            request.headers.get("host") != urlsplit(public_origin).netloc
            or not request.client
            or request.client.host not in {"127.0.0.1", "::1"}
        ):
            return HTMLResponse(
                "Use the configured Alert Desk address.", 403, headers=PRIVATE_HEADERS
            )
        # TLS terminates at the configured edge; construct links/redirects from
        # that fixed origin, never from a client-supplied forwarded scheme.
        request.scope["scheme"] = urlsplit(public_origin).scheme
        client_ip = request.client.host
        if origins.alert_desk_trust_edge_ip:
            try:
                client_ip = str(ip_address(request.headers.get("x-real-ip", "")))
            except ValueError:
                return JSONResponse({"detail": "Verified edge source required."}, 403,
                                    headers=PRIVATE_HEADERS)
        # Only the production NGINX/Apache path may supply the overwritten IP.
        # One source must not exhaust a process-wide budget for other users.
        if request.method == "POST":
            if request.headers.get("origin") != public_origin:
                return JSONResponse({"detail": "Use the Alert Desk form."}, 403,
                                    headers=PRIVATE_HEADERS)
            now = time.monotonic()
            attempts = recent_commands.pop(client_ip, deque())
            while attempts and attempts[0] <= now - 60:
                attempts.popleft()
            recent_commands[client_ip] = attempts
            while len(recent_commands) > 2048:
                recent_commands.popitem(last=False)
            if len(attempts) >= 120:
                return JSONResponse(
                    {"detail": "Too many requests. Try again in a minute."}, 429,
                    headers={**PRIVATE_HEADERS, "Retry-After": "60"},
                )
            attempts.append(now)
        response = await call_next(request)
        response.headers.update(PRIVATE_HEADERS)
        return response

    async def forward(method, path, *, session=None, payload=None, params=None, limit=32768, file_errors=False):
        headers = {"Authorization": "Bearer " + secret}
        if session:
            headers["X-Case-Session"] = session
        try:
            async with (
                httpx.AsyncClient(
                    trust_env=False, transport=transport, timeout=5, verify=tls
                ) as client,
                client.stream(
                    method,
                    private_origin + path,
                    headers=headers,
                    json=payload,
                    params=params,
                ) as response,
            ):
                if response.status_code == 404:
                    raise HTTPException(404, "This case or invitation is unavailable.")
                if response.status_code == 422:
                    if file_errors:
                        raw = await response.aread()
                        if len(raw) <= 2048:
                            detail = json_object(raw).get("detail")
                            if isinstance(detail, str) and len(detail) <= 200:
                                raise HTTPException(422, detail)
                    raise HTTPException(422, "Check your answers and try again.")
                if response.status_code == 429 and path == "/access/login/magic":
                    try:
                        seconds = max(1, min(900, int(response.headers.get("Retry-After", "900"))))
                    except ValueError:
                        seconds = 900
                    minutes = (seconds + 59) // 60
                    raise HTTPException(429, f"Too many sign-in link requests. Please try again in {minutes} minute{'s' if minutes != 1 else ''}.",
                                        headers={"Retry-After": str(seconds)})
                if response.status_code in {403, 429}:
                    raise HTTPException(response.status_code, "Wait before trying again." if response.status_code == 429 else "Sign-in verification failed or requires a fresh sign-in. Request a new link or try again.")
                if response.status_code == 409:
                    raise HTTPException(409, "Reload the case before submitting.")
                if response.status_code == 200:
                    body = bytearray()
                    async for chunk in response.aiter_bytes():
                        if len(body) + len(chunk) > limit:
                            raise ValueError("Response too large.")
                        body.extend(chunk)
                    return json_object(body)
        except (httpx.HTTPError, ValueError, TypeError):
            pass
        raise HTTPException(503, "Alert Desk is temporarily unavailable. Try again.")

    async def command(request, schema, *, limit=4096):
        if request.headers.get("origin") != public_origin:
            raise HTTPException(403, "Use the Alert Desk form.")
        raw = await bounded_json(request, limit)
        try:
            return schema.model_validate(json_object(raw))
        except (ValueError, TypeError):
            raise HTTPException(422, "Check your answers and try again.") from None

    @app.get("/alerts")
    async def page(
        request: Request,
        before: int | None = None,
        view: str = "my_cases",
        finding: str = "all",
        q: str = "",
    ):
        filters = {
            "view": view
            if view in {"my_cases", "completed", "on_hold", "all"}
            else "my_cases",
            "finding": finding
            if finding in {"all", "new", "investigating", "not_my_side", "on_my_side"}
            else "all",
            "q": q.strip()[:100],
        }
        access_session = request.cookies.get(ACCESS_COOKIE)
        if access_session:
            try:
                listing = await forward(
                    "GET",
                    "/access/alerts",
                    session=access_session,
                    params={**filters, **({"before": before} if before else {})},
                )
            except HTTPException as error:
                if error.status_code != 404:
                    return render_case(request, None, message=error.detail)
            else:
                return templates.TemplateResponse(
                    request=request,
                    name="access.html",
                    context={
                        "listing": listing,
                        "filters": filters,
                        "list_query": urlencode(
                            {**filters, **({"before": before} if before else {})}
                        ),
                    },
                )
        return templates.TemplateResponse(request=request, name="login.html", context={"account": False})

    @app.get("/alerts/login")
    def login_page(request: Request):
        response = templates.TemplateResponse(request=request, name="login.html", context={"account": False})
        if request.query_params.get("next") == "account":
            response.set_cookie(RETURN_COOKIE, "account", max_age=900, path="/alerts/auth", secure=public_origin.startswith("https://"), httponly=True, samesite="strict")
        return response

    @app.get("/alerts/login.js")
    def login_script():
        return FileResponse(ASSETS / "login.js", media_type="text/javascript")

    @app.get("/alerts/from-scan")
    async def scan_entry(request: Request, alert_id: str | None = None):
        reference = alert_id or request.cookies.get(SCAN_COOKIE, "")
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,200}", reference):
            raise HTTPException(422, "Invalid Alert ID.")
        token = request.cookies.get(ACCESS_COOKIE)
        try:
            result = await forward("GET", "/access/alerts/from-scan", session=token,
                                   params={"alert_id": reference}) if token else None
        except HTTPException as error:
            if error.status_code != 404:
                raise
            result = None
        if result is None:
            response = RedirectResponse("/alerts/login", status_code=303)
            response.set_cookie(SCAN_COOKIE, reference, max_age=1800, path="/alerts",
                secure=public_origin.startswith("https://"), httponly=True, samesite="lax")
            return response
        if result.get("state") == "available" and type(result.get("id")) is int:
            response = RedirectResponse(f"/alerts/{result['id']}", status_code=303)
            response.delete_cookie(SCAN_COOKIE, path="/alerts")
            return response
        return templates.TemplateResponse(request=request, name="scan_entry.html", context={"alert_id": reference})

    @app.get("/alerts/account")
    async def account_page(request: Request):
        token = request.cookies.get(ACCESS_COOKIE)
        if not token:
            return RedirectResponse("/alerts/login", status_code=303)
        try:
            profile = await forward("GET", "/access/login/account", session=token)
        except HTTPException as error:
            if error.status_code == 404:
                return RedirectResponse("/alerts/login", status_code=303)
            raise
        return templates.TemplateResponse(request=request, name="account.html", context={"profile": profile, "setup": request.query_params.get("setup") == "1"})

    @app.get("/alerts/auth/account")
    async def account_keys(request: Request):
        return await forward("GET", "/access/login/account", session=request.cookies.get(ACCESS_COOKIE))

    @app.post("/alerts/auth/{step}")
    async def login_command(request: Request, step: str):
        if step not in {"magic", "consume", "scope", "options", "finish", "register-options", "register-finish", "revoke", "logout"}:
            raise HTTPException(404)
        body = await command(request, LoginCommand, limit=65536)
        if step in {"finish", "register-finish"}:
            body.token = request.cookies.get(LOGIN_COOKIE)
        if step == "scope":
            body.token = request.cookies.get(CONTEXT_COOKIE)
        result = await forward("POST", "/access/login/"+step, session=request.cookies.get(ACCESS_COOKIE), payload=body.model_dump())
        if "options" in result:
            response = JSONResponse(result["options"])
            response.set_cookie(LOGIN_COOKIE, result["challenge_token"], max_age=180, path="/alerts/auth", secure=public_origin.startswith("https://"), httponly=True, samesite="strict")
        elif "token" in result:
            response = JSONResponse({"next": "/alerts/account?setup=1" if result.get("setup") else "/alerts/from-scan" if request.cookies.get(SCAN_COOKIE) else "/alerts/account" if request.cookies.get(RETURN_COOKIE) == "account" else "/alerts"})
            response.set_cookie(ACCESS_COOKIE, result["token"], max_age=result["expires"], path="/alerts", secure=public_origin.startswith("https://"), httponly=True, samesite="lax")
        elif "context" in result:
            response = JSONResponse({"scopes": result["scopes"]})
            response.set_cookie(CONTEXT_COOKIE, result["context"], max_age=180, path="/alerts/auth", secure=public_origin.startswith("https://"), httponly=True, samesite="strict")
        else:
            response = JSONResponse(result)
        if step in {"finish", "register-finish"}:
            response.delete_cookie(LOGIN_COOKIE, path="/alerts/auth")
        if step == "scope":
            response.delete_cookie(CONTEXT_COOKIE, path="/alerts/auth")
        if "token" in result:
            response.delete_cookie(RETURN_COOKIE, path="/alerts/auth")
        if step in {"logout", "revoke"}:
            response.delete_cookie(ACCESS_COOKIE, path="/alerts")
            response.delete_cookie(SCAN_COOKIE, path="/alerts")
        return response

    @app.get("/alerts/case.js")
    def script():
        return FileResponse(ASSETS / "case.js", media_type="text/javascript")

    @app.get("/alerts/comment-templates.js")
    def comment_template_script():
        return FileResponse(ASSETS / "comment-templates.js", media_type="text/javascript")

    @app.get("/alerts/portal.css")
    def portal_stylesheet():
        return FileResponse(
            ASSETS.parent / "portal" / "static" / "portal.css", media_type="text/css"
        )

    @app.get("/alerts/site-footer.css")
    def footer_stylesheet():
        from app.site import FOOTER_CSS
        return FileResponse(FOOTER_CSS, media_type="text/css")

    @app.get("/alerts/case.css")
    def stylesheet():
        return FileResponse(ASSETS / "case.css", media_type="text/css")

    @app.get("/alerts/brand/{name}")
    def brand_image(name: str):
        if name not in BRAND_FILES:
            raise HTTPException(404)
        return FileResponse(ASSETS / "brand" / name, media_type="image/png")

    @app.get("/alerts/design/{name}")
    def design_stylesheet(name: str):
        if name not in DESIGN_STYLES:
            raise HTTPException(404)
        return FileResponse(DESIGN_ASSETS / name, media_type="text/css")

    @app.post("/alerts/exchange")
    async def exchange(request: Request):
        await command(request, Capability)
        raise HTTPException(403, "Single-case email access is no longer supported. Sign in with your passkey.")

    @app.post("/alerts/findings")
    async def submit(request: Request):
        raise HTTPException(403, "Sign in with your passkey and open the case from My cases.")

    @app.get("/alerts/access.js")
    def access_script():
        return FileResponse(ASSETS / "access.js", media_type="text/javascript")

    @app.get("/alerts/access")
    def access_page(request: Request):
        return templates.TemplateResponse(
            request=request,
            name="access.html",
            context={"challenge": bool(request.cookies.get(CHALLENGE_COOKIE))},
        )

    @app.post("/alerts/access/challenge")
    async def request_code(request: Request):
        payload = await command(request, Capability)
        result = await forward(
            "POST", "/access/challenge", payload=payload.model_dump()
        )
        token = Capability.model_validate(result).token
        response = JSONResponse({"sent": True})
        response.set_cookie(
            CHALLENGE_COOKIE,
            token,
            httponly=True,
            samesite="strict",
            max_age=600,
            path="/alerts/access",
            secure=public_origin.startswith("https://"),
        )
        return response

    @app.post("/alerts/access/verify")
    async def verify_code(request: Request):
        if request.headers.get("origin") != public_origin:
            raise HTTPException(403, "Use the Alert Desk form.")
        raw = await bounded_json(request, 256)
        try:
            entered = json_object(raw)
            payload = MailboxCode(
                token=request.cookies.get(CHALLENGE_COOKIE, ""),
                code=entered.get("code"),
            )
        except (ValueError, TypeError):
            raise HTTPException(422, "Enter the verification code.") from None
        result = await forward("POST", "/access/verify", payload=payload.model_dump())
        token = Capability(token=result.get("token")).token
        response = JSONResponse({"accepted": True})
        response.delete_cookie(CHALLENGE_COOKIE, path="/alerts/access")
        response.set_cookie(
            ACCESS_COOKIE,
            token,
            httponly=True,
            samesite="lax",
            max_age=result["expires"],
            path="/alerts",
            secure=public_origin.startswith("https://"),
        )
        return response

    @app.get("/alerts/{identifier:int}/original-data")
    async def original_data_page(request: Request, identifier: int):
        result = await forward("GET", f"/access/alerts/{identifier}/original-data",
                               session=request.cookies.get(ACCESS_COOKIE))
        return templates.TemplateResponse(request=request, name="original_data.html", context={
            "original": result, "identifier": identifier, "synthetic_smoke": result.get("synthetic", False)})

    @app.get("/alerts/{identifier:int}")
    async def organisation_case(request: Request, identifier: int):
        session = request.cookies.get(ACCESS_COOKIE)
        if session:
            try:
                case = await forward(
                    "GET", f"/access/alerts/{identifier}", session=session
                )
            except HTTPException as error:
                if error.status_code != 404:
                    raise
            else:
                filters = {
                    name: request.query_params[name][:100]
                    for name in ("view", "finding", "q", "before")
                    if name in request.query_params
                }
                back_url = "/alerts" + (f"?{urlencode(filters)}" if filters else "")
                return render_case(
                    request, case, organisation_case=True, back_url=back_url
                )
        return render_case(
            request,
            None,
            organisation_case=True,
            status_code=404,
            message="This alert is unavailable. If your session has expired, ask SMVS for a new invitation.",
        )

    @app.post("/alerts/{identifier:int}/findings")
    async def organisation_findings(request: Request, identifier: int):
        session = request.cookies.get(ACCESS_COOKIE)
        if not session:
            raise HTTPException(404, "Case unavailable.")
        payload = await command(request, Findings)
        result = await forward(
            "POST",
            f"/access/alerts/{identifier}/findings",
            session=session,
            payload=payload.model_dump(mode="json"),
        )
        if result.get("received") is not True:
            raise HTTPException(
                503, "Alert Desk is temporarily unavailable. Try again."
            )
        return result

    @app.get("/alerts/attachments.js")
    def attachment_script():
        return FileResponse(ASSETS / "attachments.js", media_type="text/javascript")

    @app.get("/alerts/{identifier:int}/attachments")
    async def attachment_list(request: Request, identifier: int):
        return await forward("GET", f"/access/alerts/{identifier}/attachments", session=template_session(request))

    @app.post("/alerts/{identifier:int}/attachments")
    async def attachment_upload(request: Request, identifier: int):
        token = template_session(request)
        body = await command(request, Upload, limit=MAX_JSON)
        return await forward("POST", f"/access/alerts/{identifier}/attachments", session=token, payload=body.model_dump(mode="json"), file_errors=True)

    @app.get("/alerts/{identifier:int}/attachments/{attachment_id:int}")
    async def attachment_download(request: Request, identifier: int, attachment_id: int):
        data = await forward("GET", f"/access/alerts/{identifier}/attachments/{attachment_id}", session=template_session(request), limit=MAX_JSON)
        return Response(base64.b64decode(data["content"], validate=True), media_type="application/octet-stream",
            headers={"Content-Disposition": "attachment; filename*=UTF-8''" + quote(data["filename"], safe=""), "X-Content-Type-Options": "nosniff"})

    @app.get("/alerts/{identifier:int}/templates")
    async def template_library(request: Request, identifier: int):
        case = await forward("GET", f"/access/alerts/{identifier}", session=template_session(request))
        return render_template_library(request, case)

    @app.get("/alerts/templates")
    async def template_library_entry(request: Request):
        listing = await forward("GET", "/access/alerts", session=template_session(request), params={"view": "all"})
        if not listing["rows"]:
            return templates.TemplateResponse(request=request, name="comment_templates.html", context={
                "case": None, "listing": listing, "assets": "/alerts", "my_cases_url": "/alerts", "library_active": True,
            })
        case = await forward("GET", f"/access/alerts/{listing['rows'][0]['id']}", session=template_session(request))
        # Choose an authorised context for the unchanged, case-scoped audit API.
        from starlette.responses import RedirectResponse
        query = urlencode({"return": "cases", **{k: request.query_params[k][:100] for k in ("view", "finding", "q", "before") if k in request.query_params}})
        return RedirectResponse(f"/alerts/{case['publication']}/templates?{query}", status_code=303)

    @app.get("/alerts/{identifier:int}/comment-templates")
    async def list_templates(request: Request, identifier: int):
        return await forward("GET", f"/access/alerts/{identifier}/comment-templates",
                             session=template_session(request))

    @app.get("/alerts/{identifier:int}/comment-templates/{template_id:int}")
    async def read_template(request: Request, identifier: int, template_id: int):
        return await forward("GET", f"/access/alerts/{identifier}/comment-templates/{template_id}",
                             session=template_session(request))

    def template_session(request):
        session = request.cookies.get(ACCESS_COOKIE)
        if not session:
            raise HTTPException(404, "Alert Desk access unavailable.")
        return session

    @app.post("/alerts/{identifier:int}/comment-templates")
    async def change_template(request: Request, identifier: int):
        from app.alert_desk.template_schema import TemplateCommand

        session = template_session(request)
        payload = await command(request, TemplateCommand, limit=8192)
        try:
            return await forward("POST", f"/access/alerts/{identifier}/comment-templates",
                                 session=session, payload=payload.model_dump())
        except HTTPException as error:
            if error.status_code == 409:
                raise HTTPException(409, "The template changed or its name is already in use. Reload the list.") from None
            raise

    return app


def local_app():
    from app.alert_desk.settings import AlertDeskSettings

    settings = AlertDeskSettings()
    settings.require_enabled()
    return create_app(
        os.environ.get("ALERT_DESK_PILOT_SECRET", ""),
        public_origin=settings.alert_desk_public_origin,
        private_origin=settings.alert_desk_private_origin,
        configuration=settings,
    )
