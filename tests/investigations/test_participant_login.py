import json
import secrets
from datetime import timedelta
from hashlib import sha256

import cbor2
import httpx
import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient
from sqlalchemy import select
from webauthn.helpers import bytes_to_base64url

from app.alert_desk.test_workspace import create_workspace, fixture_database
from app.alert_desk.web import ACCESS_COOKIE
from app.alert_desk.web import create_app as gateway
from app.domain.investigations import participant_auth as auth
from app.domain.investigations import pilot, pilot_mail
from app.domain.investigations.pilot_api import create_app
from app.domain.models import (
    AlertDeskAccess,
    AlertDeskAuthEvent,
    AlertDeskParticipantPasskey,
    AlertDeskParticipantSession,
    CRMContact,
)

ORIGIN = "http://localhost:8021"
HEADERS = {"Origin": ORIGIN}
SECRET = "participant-login-test-secret-" * 2


@pytest.fixture
def login(tmp_path, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.setenv("ALERT_DESK_PUBLIC_ORIGIN", ORIGIN)
    engine, factory = fixture_database(tmp_path / "auth.db")
    create_workspace(factory)
    messages = []
    monkeypatch.setattr(
        pilot_mail, "send_signin", lambda email, token: messages.append((email, token))
    )
    private = create_app(factory, SECRET)
    public = gateway(
        SECRET,
        public_origin=ORIGIN,
        private_origin="http://127.0.0.1:8017",
        transport=httpx.ASGITransport(app=private),
    )
    with TestClient(public, base_url=ORIGIN, client=("127.0.0.1", 1234)) as client:
        yield client, factory, messages
    engine.dispose()


def post(client, step, **body):
    return client.post("/alerts/auth/" + step, json=body, headers=HEADERS)


def setup_session(client, factory, role="mah"):
    with factory.begin() as session:
        grant = session.scalar(
            select(AlertDeskAccess).where(AlertDeskAccess.role == role)
        )
        result = auth.new_session(session, grant, SECRET, "setup")
    client.cookies.set(
        ACCESS_COOKIE, result["token"], path="/alerts", domain="localhost.local"
    )
    return result["token"]


def registration(options, *, origin=ORIGIN):
    private = ec.generate_private_key(ec.SECP256R1())
    key = private.public_key().public_numbers()
    cid = secrets.token_bytes(32)
    cose = cbor2.dumps(
        {
            1: 2,
            3: -7,
            -1: 1,
            -2: key.x.to_bytes(32, "big"),
            -3: key.y.to_bytes(32, "big"),
        }
    )
    data = json.dumps(
        {"type": "webauthn.create", "challenge": options["challenge"], "origin": origin}
    ).encode()
    authenticator = (
        sha256(b"localhost").digest()
        + b"\x45"
        + bytes(4)
        + bytes(16)
        + len(cid).to_bytes(2, "big")
        + cid
        + cose
    )
    attestation = cbor2.dumps({"fmt": "none", "attStmt": {}, "authData": authenticator})
    return private, {
        "id": bytes_to_base64url(cid),
        "rawId": bytes_to_base64url(cid),
        "type": "public-key",
        "response": {
            "clientDataJSON": bytes_to_base64url(data),
            "attestationObject": bytes_to_base64url(attestation),
        },
    }


def register(client, origin=ORIGIN):
    options = client.post(
        "/alerts/auth/register-options", json={}, headers={"Origin": origin}
    ).json()
    private, credential = registration(options, origin=origin)
    result = client.post(
        "/alerts/auth/register-finish",
        json={"credential": credential},
        headers={"Origin": origin},
    )
    assert result.status_code == 200, result.text
    return private, credential, options["user"]["id"]


def assertion(
    private, credential, options, handle, *, origin=ORIGIN, uv=True, counter=1
):
    data = json.dumps(
        {"type": "webauthn.get", "challenge": options["challenge"], "origin": origin}
    ).encode()
    authenticator = (
        sha256(b"localhost").digest()
        + (b"\x05" if uv else b"\x01")
        + counter.to_bytes(4, "big")
    )
    return {
        **credential,
        "response": {
            "clientDataJSON": bytes_to_base64url(data),
            "authenticatorData": bytes_to_base64url(authenticator),
            "signature": bytes_to_base64url(
                private.sign(
                    authenticator + sha256(data).digest(), ec.ECDSA(hashes.SHA256())
                )
            ),
            "userHandle": handle,
        },
    }


def test_email_links_cannot_bypass_passkeys_or_send_mail(login):
    client, factory, messages = login
    assert "Email me a sign-in link" not in client.get("/alerts/login").text
    answers = [
        post(client, "magic", email=email).json()
        for email in ("mah@example.test", "unknown@example.test")
    ]
    assert answers[0] == answers[1] and messages == []
    with factory.begin() as session:
        scopes = auth.scopes_for_email(session, "mah@example.test", SECRET)
        old = auth.issue_token(session, "magic", {"scopes": scopes}, 15)
    assert post(client, "consume", token=old).status_code == 403
    assert client.get("/alerts/auth/account").status_code == 404


def test_setup_has_no_case_or_attachment_access_and_registering_rotates_it(login):
    client, factory, _ = login
    raw = setup_session(client, factory)
    assert "Sign in to Alert Desk" in client.get("/alerts").text
    assert client.get("/alerts/1").status_code == 404
    assert client.get("/alerts/1/attachments").status_code == 404
    profile = client.get("/alerts/auth/account").json()
    assert profile["setup"] and profile["keys"] == []
    page = client.get("/alerts/account").text
    assert "Complete your setup" in page and "Later →" not in page
    register(client)
    assert client.cookies.get(ACCESS_COOKIE) != raw
    assert "MAH" in client.get("/alerts").text
    with factory() as session:
        assert session.get(AlertDeskParticipantSession, pilot.digest(raw)).revoked_at
        assert (
            session.get(
                AlertDeskParticipantSession,
                pilot.digest(client.cookies.get(ACCESS_COOKIE)),
            ).purpose
            == "passkey"
        )
    client.cookies.set(ACCESS_COOKIE, raw, path="/alerts", domain="localhost.local")
    assert client.get("/alerts/auth/account").status_code == 404


def test_real_passkey_authentication_replay_and_logout(login):
    client, factory, _ = login
    setup_session(client, factory)
    private, credential, handle = register(client)
    assert post(client, "logout").status_code == 200
    options = post(client, "options", email="mah@example.test").json()
    answer = assertion(private, credential, options, handle)
    response = post(client, "finish", credential=answer)
    assert response.status_code == 200 and response.json() == {"next": "/alerts"}
    assert "MAH" in client.get("/alerts").text
    assert post(client, "finish", credential=answer).status_code == 403
    with factory() as session:
        key = session.scalar(select(AlertDeskParticipantPasskey))
        assert key.sign_count == 1 and key.last_used_at


@pytest.mark.parametrize(
    "failure",
    [
        "wrong_email",
        "origin",
        "uv",
        "handle",
        "revoked",
        "contact",
        "scope",
        "invitation",
        "counter",
    ],
)
def test_passkey_refuses_wrong_identity_origin_uv_revocation_and_rebinding(
    login, failure
):
    client, factory, _ = login
    setup_session(client, factory)
    private, credential, handle = register(client)
    options = post(
        client,
        "options",
        email="end_user@example.test"
        if failure == "wrong_email"
        else "mah@example.test",
    ).json()
    changes = {}
    if failure == "origin":
        changes["origin"] = "https://attacker.example.test"
    if failure == "uv":
        changes["uv"] = False
    if failure == "handle":
        handle = bytes_to_base64url(b"wrong-user")
    with factory.begin() as session:
        grant = session.scalar(
            select(AlertDeskAccess).where(AlertDeskAccess.role == "mah")
        )
        if failure == "revoked":
            session.scalar(select(AlertDeskParticipantPasskey)).revoked_at = pilot.now()
        if failure == "contact":
            session.get(CRMContact, grant.contact_id).version += 1
        if failure == "scope":
            grant.scope_key = "different"
        if failure == "invitation":
            grant.invited_at += timedelta(seconds=1)
        if failure == "counter":
            session.scalar(select(AlertDeskParticipantPasskey)).sign_count = 2
    assert (
        post(
            client,
            "finish",
            credential=assertion(private, credential, options, handle, **changes),
        ).status_code
        == 403
    )


def test_setup_expiry_failed_origin_and_session_expiry(login):
    client, factory, _ = login
    raw = setup_session(client, factory)
    options = post(client, "register-options").json()
    _, credential = registration(options, origin="https://attacker.example.test")
    assert post(client, "register-finish", credential=credential).status_code == 403
    assert post(client, "register-finish", credential=credential).status_code == 403
    with factory.begin() as session:
        session.get(AlertDeskParticipantSession, pilot.digest(raw)).expires_at = (
            pilot.now() - timedelta(seconds=1)
        )
    assert client.get("/alerts/auth/account").status_code == 404
    assert post(client, "register-options").status_code == 404


def test_last_key_cannot_be_revoked_and_freshness_is_enforced(login):
    client, factory, _ = login
    setup_session(client, factory)
    register(client)
    key = client.get("/alerts/auth/account").json()["keys"][0]["id"]
    assert post(client, "revoke", key=key).status_code == 409
    register(client)
    with factory.begin() as session:
        row = session.get(
            AlertDeskParticipantSession, pilot.digest(client.cookies.get(ACCESS_COOKIE))
        )
        row.created_at = pilot.now() - timedelta(minutes=11)
    assert post(client, "register-options").status_code == 403
    assert post(client, "revoke", key=key).status_code == 403
    with factory.begin() as session:
        row = session.get(
            AlertDeskParticipantSession, pilot.digest(client.cookies.get(ACCESS_COOKIE))
        )
        row.created_at = pilot.now()
    assert post(client, "revoke", key=key).status_code == 200
    assert client.get("/alerts/auth/account").status_code == 404


def test_recovery_rotates_all_proofs_and_requires_explicit_reset(login):
    from app.domain.investigations import access

    client, factory, _ = login
    setup_session(client, factory)
    private, credential, handle = register(client)
    options = post(client, "options", email="mah@example.test").json()
    old = client.cookies.get(ACCESS_COOKIE)
    with factory.begin() as session:
        grant = session.scalar(
            select(AlertDeskAccess).where(AlertDeskAccess.role == "mah")
        )
        with pytest.raises(ValueError, match="Passkeys already exist"):
            access.restart_onboarding(
                session, grant, SECRET, 1, "Identity checked by telephone"
            )
        token, email = access.restart_onboarding(
            session, grant, SECRET, 1, "Identity checked by telephone", reset=True
        )
        grant.sent_at = pilot.now()
    assert email == "mah@example.test" and old != token
    assert client.get("/alerts/auth/account").status_code == 404
    assert (
        post(
            client, "finish", credential=assertion(private, credential, options, handle)
        ).status_code
        == 403
    )
    with factory() as session:
        assert all(
            key.revoked_at
            for key in session.scalars(select(AlertDeskParticipantPasskey))
        )
        assert (
            session.scalar(
                select(AlertDeskAuthEvent).where(
                    AlertDeskAuthEvent.kind == "Access reset"
                )
            ).data["reason"]
            == "Identity checked by telephone"
        )


def test_csrf_unknown_options_and_account_navigation(login):
    client, factory, _ = login
    assert (
        client.post(
            "/alerts/auth/options",
            json={"email": "mah@example.test"},
            headers={"Origin": "https://attacker.test"},
        ).status_code
        == 403
    )
    unknown = post(client, "options", email="unknown@example.test").json()
    known = post(client, "options", email="mah@example.test").json()
    assert set(unknown) == set(known) and unknown.get("allowCredentials") == known.get(
        "allowCredentials"
    )
    setup_session(client, factory)
    register(client)
    page = client.get("/alerts/account").text
    assert 'aria-current="page">My account' in page and "Access recovery" in page
    assert "Email sign-in link available" not in page


def test_scan_entry_requires_signin_and_preserves_only_a_scoped_return(login):
    client, factory, _ = login
    response = client.get("/alerts/from-scan?alert_id=DEMO-A3-1")
    assert "Sign in to Alert Desk" in response.text
    setup_session(client, factory, role="end_user")
    register(client)
    assert (
        "Your investigation" in client.get("/alerts/from-scan?alert_id=DEMO-A3-1").text
    )
    for reference in ("unknown", "DEMO-A24-FOREIGN"):
        assert (
            "Alert not available yet"
            in client.get("/alerts/from-scan", params={"alert_id": reference}).text
        )
    assert (
        client.get(
            "/alerts/from-scan", params={"alert_id": "https://attacker.test"}
        ).status_code
        == 422
    )


def test_hosted_legacy_mailbox_sessions_are_refused(login, monkeypatch):
    _client, factory, _ = login
    raw = secrets.token_urlsafe(32)
    with factory.begin() as session:
        grant = session.scalar(
            select(AlertDeskAccess).where(AlertDeskAccess.role == "mah")
        )
        grant.session_hash, grant.session_expires_at = (
            pilot.digest(raw),
            pilot.now() + timedelta(hours=8),
        )
    monkeypatch.setenv("ENVIRONMENT", "test")
    with factory() as session:
        assert auth.resolve_session(session, raw, SECRET) is None


def test_retired_single_case_mailbox_routes_cannot_bypass_passkeys(login):
    client, _, _ = login
    token = "x" * 43
    assert (
        client.post(
            "/alerts/exchange", json={"token": token}, headers=HEADERS
        ).status_code
        == 403
    )
    assert client.post("/alerts/findings", json={}, headers=HEADERS).status_code == 403
    from app.alert_desk.schema import COOKIE

    client.cookies.set(COOKIE, token, path="/alerts", domain="localhost.local")
    assert "Sign in to Alert Desk" in client.get("/alerts").text


def test_operations_recovery_route_is_stale_guarded_and_reports_delivery_failure(
    login, monkeypatch
):
    client, factory, _ = login
    setup_session(client, factory)
    register(client)
    monkeypatch.setenv("ALERT_DESK_PILOT_SECRET", SECRET)
    app = create_workspace(factory)
    from app.portal import collaboration_routes
    from app.portal.collaboration_routes import router
    config = collaboration_routes.get_settings().model_copy(update={"portal_auth_origin": ORIGIN, "environment": "development"})
    monkeypatch.setattr(collaboration_routes, "get_settings", lambda: config)
    app.include_router(router)
    with factory() as session:
        grant = session.scalar(
            select(AlertDeskAccess).where(AlertDeskAccess.role == "mah")
        )
        identifier, basis = grant.id, grant.invited_at.isoformat()
    path = f"/workflows/alert-desk/{identifier}/onboarding"

    def failed(*args):
        raise ValueError("Synthetic delivery unavailable")

    monkeypatch.setattr(pilot_mail, "send_access", failed)
    with TestClient(app, base_url=ORIGIN, client=("127.0.0.1", 4321)) as staff:
        data = {
            "basis": basis,
            "mode": "resend",
            "reason": "Identity checked by telephone",
        }
        assert staff.post(path, data=data, headers=HEADERS).status_code == 409
        response = staff.post(path, data={**data, "mode": "reset"}, headers=HEADERS)
        assert (
            response.status_code == 200
            and "delivery was not confirmed" in response.text
        )
        assert (
            staff.post(
                path, data={**data, "mode": "reset"}, headers=HEADERS
            ).status_code
            == 409
        )
        with factory() as session:
            grant = session.get(AlertDeskAccess, identifier)
            assert grant.sent_at is None
            new_basis = grant.invited_at.isoformat()
            assert all(
                key.revoked_at
                for key in session.scalars(select(AlertDeskParticipantPasskey))
            )
        sent = []
        monkeypatch.setattr(
            pilot_mail, "send_access", lambda email, token: sent.append(email)
        )
        response = staff.post(path, data={**data, "basis": new_basis}, headers=HEADERS)
        assert response.status_code == 200 and sent == ["mah@example.test"]


def test_legacy_acceptance_requires_passkey_setup_until_a_key_is_registered(login, monkeypatch):
    client, factory, _ = login
    monkeypatch.setenv("ALERT_DESK_PILOT_SECRET", SECRET)
    from app.portal.collaboration_routes import access_directory

    with factory.begin() as session:
        grant = session.scalar(select(AlertDeskAccess).where(AlertDeskAccess.role == "mah"))
        identifier = grant.id
        grant.accepted_at = pilot.now() - timedelta(days=2)
        grant.invite_expires_at = pilot.now() - timedelta(days=1)
    with factory() as session:
        row = next(row for row in access_directory(session) if row["grant"] and row["grant"].id == identifier)
        assert row["status"] == "Passkey setup required"
    setup_session(client, factory)
    register(client)
    with factory() as session:
        row = next(row for row in access_directory(session) if row["grant"] and row["grant"].id == identifier)
        assert row["status"] == "Passkey configured"
