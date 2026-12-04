"""Administrator-only configurator; preview is a non-mutating same-origin POST."""

import json
from hashlib import sha256
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app.domain.exceptions import automatic_repeat, rule_conditions, rule_engine
from app.domain.models import (
    ExceptionRule,
    ExceptionRuleRevision,
    IntelligenceRuleRevision,
)
from app.portal import exception_queries
from app.portal.exception_routes import review_form
from app.portal.routes import DbSession, templates

router = APIRouter()
BASE = "/intelligence/exception-rules"


def script_revision(name):
    # Content-derived URL changes whenever this editor's browser code changes.
    return sha256((Path(__file__).parent / "static" / name).read_bytes()).hexdigest()[
        :16
    ]


def admin(request):
    user = getattr(request.state, "portal_user", None)
    if not user or not getattr(user, "is_admin", False):
        raise HTTPException(
            403, "An administrator account is required to configure exception rules."
        )
    return user


def owned(session, namespace, identifier):
    row = session.get(ExceptionRule, identifier)
    if not row or row.source_namespace != namespace:
        raise HTTPException(404, "Exception rule not found.")
    return row


def draft():
    return {
        "name": "",
        "version": 0,
        "enabled": False,
        "configuration": {
            "conditions": {
                "all": [{"field": "errorCode", "operator": "equals", "value": ""}]
            },
            "action": "complete_local",
            "require_audit": False,
        },
        "reason": "",
    }


def editor(
    request,
    session,
    namespace,
    row=None,
    *,
    values=None,
    preview=None,
    error=None,
    status=200,
    confirming=False,
):
    values = values or (
        {
            "name": row.name,
            "version": row.version,
            "enabled": row.enabled,
            "configuration": rule_engine.generic_configuration(row.configuration),
            "reason": "",
        }
        if row
        else draft()
    )
    history = (
        session.scalars(
            select(ExceptionRuleRevision)
            .where(ExceptionRuleRevision.rule_id == row.id)
            .order_by(ExceptionRuleRevision.version.desc())
            .limit(20)
        ).all()
        if row
        else []
    )
    return templates.TemplateResponse(
        request=request,
        name="exception_rule_editor.html",
        context={
            "title": values["name"] or "New rule",
            "active": "intelligence",
            "row": row,
            "values": values,
            "fields": rule_conditions.FIELDS,
            "operators": rule_conditions.OPERATORS,
            "history": history,
            "preview": preview,
            "error": error,
            "namespace": namespace,
            "confirming": confirming,
            "rules_script_revision": script_revision("exception-rules.js"),
            "execution_order": next(
                (
                    i
                    for i, item in enumerate(
                        rule_engine.ordered_rules(session, namespace), 1
                    )
                    if row and item.id == row.id
                ),
                len(rule_engine.ordered_rules(session, namespace)) + 1,
            ),
        },
        status_code=status,
    )


@router.get(BASE, include_in_schema=False)
def index(request: Request, session: DbSession):
    admin(request)
    ns = exception_queries.namespace(session)
    rows = rule_engine.ordered_rules(session, ns)
    history = session.scalars(
        select(ExceptionRuleRevision)
        .join(ExceptionRule, ExceptionRuleRevision.rule_id == ExceptionRule.id)
        .where(ExceptionRule.source_namespace == ns)
        .order_by(
            ExceptionRuleRevision.created_at.desc(), ExceptionRuleRevision.id.desc()
        )
        .limit(50)
    ).all()
    return templates.TemplateResponse(
        request=request,
        name="exception_rules.html",
        context={
            "title": "Rules",
            "active": "intelligence",
            "rows": rows,
            "order_script_revision": script_revision("rule-order.js"),
            "history": history,
            "legacy_history": session.scalars(
                select(IntelligenceRuleRevision)
                .where(IntelligenceRuleRevision.source_namespace == ns)
                .order_by(IntelligenceRuleRevision.created_at.desc())
                .limit(50)
            ).all(),
            "namespace": ns,
        },
    )


@router.get(BASE + "/new", include_in_schema=False)
def new(request: Request, session: DbSession):
    admin(request)
    return editor(request, session, exception_queries.namespace(session))


@router.post(BASE + "/order", include_in_schema=False)
async def save_order(request: Request, session: DbSession):
    user = admin(request)
    data = await review_form(request)
    if not exception_queries.namespace(session):
        raise HTTPException(409, "Import exceptions before ordering rules.")
    try:
        rule_engine.reorder(
            session,
            exception_queries.namespace(session),
            json.loads(data.get("order", "")),
            actor=f"Portal user {user.id}",
        )
        session.commit()
    except automatic_repeat.PolicyChanged as error:
        session.rollback()
        raise HTTPException(409, str(error)) from None
    except (ValueError, TypeError, KeyError) as error:
        session.rollback()
        raise HTTPException(422, str(error)) from None
    return RedirectResponse(BASE + "?ordered=1", status_code=303)


@router.get(BASE + "/{identifier}", include_in_schema=False)
def detail(identifier: int, request: Request, session: DbSession):
    admin(request)
    ns = exception_queries.namespace(session)
    return editor(request, session, ns, owned(session, ns, identifier))


async def submit(request, session, identifier, *, preview_only):
    user = admin(request)
    data = await review_form(request)
    ns = exception_queries.namespace(session)
    if not ns:
        raise HTTPException(409, "Import exceptions before configuring rules.")
    row = owned(session, ns, identifier) if identifier else None
    values = draft()
    try:
        version = int(data.get("version", ""))
        if version != (row.version if row else 0):
            raise automatic_repeat.PolicyChanged(
                "The rule changed. Reload before saving or previewing."
            )
        if row and data.get("intent") == "pause":
            rule_engine.save(
                session,
                ns,
                row.id,
                row.version,
                name=row.name,
                config=row.configuration,
                enabled=False,
                actor=f"Portal user {user.id}",
                reason="Rule paused.",
            )
            session.commit()
            return RedirectResponse(f"{BASE}/{row.id}?saved=1", status_code=303)
        tree = json.loads(data.get("conditions", ""))
        submitted = {
            "conditions": tree,
            "action": data.get("action"),
            "require_audit": data.get("require_audit") == "yes",
            "closing_note": data.get("closing_note", ""),
        }
        values = {
            "name": data.get("name", "").strip(),
            "version": version,
            "enabled": data.get("enabled") == "yes",
            "configuration": submitted,
            "reason": data.get("reason", "").strip(),
        }
        if row and "execution_order" in row.configuration:
            submitted["execution_order"] = row.configuration["execution_order"]
        config = rule_engine.configuration(submitted)
        values["configuration"] = config
        if preview_only:
            result = rule_engine.preview(
                session, ns, config, identifier=identifier or 0
            )
            return editor(request, session, ns, row, values=values, preview=result)
        intent = data.get("intent", "")
        if intent not in {
            "",
            "save",
            "save_draft",
            "pause",
            "review_activation",
            "activate",
        }:
            raise ValueError("Choose a supported rule action.")
        if intent:
            values["enabled"] = intent in {"review_activation", "activate"} or bool(
                row and row.enabled and intent == "save"
            )
        if intent == "review_activation":
            result = rule_engine.preview(
                session, ns, config, identifier=identifier or 0
            )
            return editor(
                request,
                session,
                ns,
                row,
                values=values,
                preview=result,
                confirming=True,
            )
        if intent == "save" and values["enabled"]:
            result = rule_engine.preview(
                session, ns, config, identifier=identifier or 0
            )
            return editor(
                request,
                session,
                ns,
                row,
                values=values,
                preview=result,
                confirming=True,
            )
        if values["enabled"] and data.get("acknowledge") != "yes":
            raise ValueError(
                "Confirm that activation applies to retained and future matching exceptions. The first executable rule in the displayed order wins."
            )
        saved = rule_engine.save(
            session,
            ns,
            identifier,
            version,
            name=values["name"],
            config=config,
            enabled=values["enabled"],
            actor=f"Portal user {user.id}",
            reason=values["reason"],
        )
        session.commit()
        return RedirectResponse(f"{BASE}/{saved.id}?saved=1", status_code=303)
    except automatic_repeat.PolicyChanged as error:
        session.rollback()
        raise HTTPException(409, str(error)) from None
    except (IntegrityError, StaleDataError):
        session.rollback()
        raise HTTPException(409, "The rule changed. Reload before saving.") from None
    except (ValueError, TypeError, RecursionError) as error:
        session.rollback()
        return editor(
            request, session, ns, row, values=values, error=str(error), status=422
        )


@router.post(BASE + "/new/{action}", include_in_schema=False)
async def create_action(action: str, request: Request, session: DbSession):
    if action not in {"save", "preview"}:
        raise HTTPException(404)
    return await submit(request, session, None, preview_only=action == "preview")


@router.post(BASE + "/{identifier}/{action}", include_in_schema=False)
async def update_action(
    identifier: int, action: str, request: Request, session: DbSession
):
    if action not in {"save", "preview"}:
        raise HTTPException(404)
    return await submit(request, session, identifier, preview_only=action == "preview")
