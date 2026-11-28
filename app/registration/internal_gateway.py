"""Dedicated private API: only two authenticated registration commands, no portal."""

import hmac
from ipaddress import ip_address

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm.exc import StaleDataError

from app.connect.protocol import (
    PRIVATE_HEADERS,
    bounded_json,
    json_object,
    verify_signature,
)
from app.domain.models import RegistrationReceipt
from app.registration import internal_service
from app.registration.schema import parse_submission


def create_app(settings, factory, *, participant_app=None):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    allowed = {
        ip_address(value.strip())
        for value in settings.registration_api_allowed_ips.split(",")
        if value.strip()
    }

    @app.middleware("http")
    async def protect(request, call_next):
        try:
            permitted = request.client and ip_address(request.client.host) in allowed
        except ValueError:
            permitted = False
        if not permitted:
            return JSONResponse(
                {"detail": "This source cannot access the registration API."},
                403,
                headers=PRIVATE_HEADERS,
            )
        # The mounted participant API authenticates its own independent bearer.
        # The socket source allow-list applies to both applications.
        path = request.scope["path"]
        if participant_app is not None and (
            path == "/v1/alert-desk" or path.startswith("/v1/alert-desk/")
        ):
            response = await call_next(request)
            response.headers.update(PRIVATE_HEADERS)
            return response
        expected = "Bearer " + settings.connect_api_secret.get_secret_value()
        if not hmac.compare_digest(
            request.headers.get("authorization", "").encode(), expected.encode()
        ):
            return JSONResponse(
                {"detail": "Registration API authentication required."},
                401,
                headers=PRIVATE_HEADERS,
            )
        response = await call_next(request)
        response.headers.update(PRIVATE_HEADERS)
        return response

    @app.post("/v1/registrations/submissions")
    async def submissions(request: Request):
        raw = await bounded_json(request, 128 * 1024)
        if not verify_signature(
            raw,
            request.headers.get("tally-signature", ""),
            settings.tally_registration_signing_secret.get_secret_value(),
        ):
            raise HTTPException(401, "Invalid webhook signature.")
        try:
            payload = json_object(raw)
            event, submission, _, _ = parse_submission(payload)
        except (ValueError, TypeError, KeyError, UnicodeError, AttributeError):
            raise HTTPException(422, "Invalid registration submission.") from None
        try:
            with factory.begin() as session:
                internal_service.receive(session, payload, settings)
        except IntegrityError:
            # Only acknowledge a concurrent retry AFTER its complete CRM transaction committed.
            from app.domain.models import EndUserRegistration

            with factory() as session:
                receipt = session.scalar(
                    select(RegistrationReceipt).where(
                        or_(
                            RegistrationReceipt.event_id == event,
                            RegistrationReceipt.submission_id == submission,
                        )
                    )
                )
                if receipt is None or not session.scalar(
                    select(EndUserRegistration.id).where(
                        EndUserRegistration.intake_id == receipt.id
                    )
                ):
                    raise HTTPException(
                        503, "Registration processing is temporarily unavailable."
                    ) from None
        except (SQLAlchemyError, ValueError):
            raise HTTPException(
                503, "Registration processing is temporarily unavailable."
            ) from None
        return {"received": True}

    @app.post("/v1/registrations/confirm")
    async def confirmation(request: Request):
        try:
            body = json_object(await bounded_json(request, 2048))
            if set(body) != {"token"}:
                raise ValueError()
        except (ValueError, KeyError, TypeError, UnicodeError):
            raise HTTPException(400, "Invalid confirmation.") from None
        try:
            with factory.begin() as session:
                accepted = internal_service.confirm(
                    session, body.get("token"), settings
                )
        except StaleDataError:
            accepted = False
        except SQLAlchemyError:
            raise HTTPException(
                503, "Registration processing is temporarily unavailable."
            ) from None
        if not accepted:
            raise HTTPException(400, "Invalid confirmation.")
        return {"confirmed": True}

    if participant_app is not None:
        app.mount("/v1/alert-desk", participant_app)
    return app


def from_environment():
    from app.core.db.session import get_session_factory
    from app.registration.internal_settings import InternalRegistrationSettings

    settings = InternalRegistrationSettings()
    factory = get_session_factory()
    participant = None
    from app.alert_desk.settings import AlertDeskSettings

    if settings.environment == "production" and AlertDeskSettings().alert_desk_production_enabled:
        import os

        from app.domain.investigations.pilot_api import create_app as participant_api

        participant_settings = AlertDeskSettings()
        if participant_settings.environment != "production":
            raise RuntimeError("Production participant activation requires ENVIRONMENT=production.")
        participant_settings.require_enabled()
        secret = os.environ.get("ALERT_DESK_PILOT_SECRET", "")
        if secret in {
            settings.connect_api_secret.get_secret_value(),
            settings.tally_registration_signing_secret.get_secret_value(),
            settings.registration_encryption_key.get_secret_value(),
        }:
            raise RuntimeError("Participant and registration credentials must be independent.")
        participant = participant_api(factory, secret, allowed_ips=(
            v.strip() for v in settings.registration_api_allowed_ips.split(",") if v.strip()
        ))
    return create_app(settings, factory, participant_app=participant)
