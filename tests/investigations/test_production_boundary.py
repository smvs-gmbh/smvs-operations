"""Production transport, credential separation and source-fair admission."""

import ssl

import certifi
import httpx
import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from app.alert_desk.settings import AlertDeskSettings
from app.alert_desk.web import create_app as gateway
from app.domain.investigations.pilot_api import create_app as private_api
from app.registration.internal_gateway import create_app as registration_api
from app.registration.internal_settings import InternalRegistrationSettings

SECRET = "participant-only-test-key-" * 3
ORIGIN = "https://connect.example.test"
PRIVATE = "https://10.10.1.2:8443/v1/alert-desk"


def configuration(**overrides):
    values = {"_env_file": None, "environment": "production",
              "alert_desk_production_enabled": True,
              "alert_desk_public_origin": ORIGIN,
              "alert_desk_private_origin": PRIVATE,
              "alert_desk_private_ca": certifi.where(),
              "alert_desk_trust_edge_ip": True}
    values.update(overrides)
    return AlertDeskSettings(**values)


@pytest.mark.parametrize("changes", [
    {"alert_desk_production_enabled": False},
    {"alert_desk_private_origin": "http://10.10.1.2:8443/v1/alert-desk"},
    {"alert_desk_private_origin": "https://127.0.0.1:8443/v1/alert-desk"},
    {"alert_desk_private_origin": "https://169.254.169.254/v1/alert-desk"},
    {"alert_desk_private_origin": "https://example.test/v1/alert-desk"},
    {"alert_desk_private_origin": "https://10.10.1.2:8443/arbitrary"},
    {"alert_desk_private_ca": "/missing/ca.pem"},
    {"alert_desk_trust_edge_ip": False},
    {"alert_desk_public_origin": "http://localhost:8021"},
])
def test_production_requires_deliberate_gate_fixed_private_tls_ca_and_edge(changes):
    with pytest.raises((ValueError, RuntimeError)):
        configuration(**changes).require_enabled()


def test_gateway_uses_verified_tls_fixed_destination_and_source_fair_limits(monkeypatch):
    calls = []
    contexts = []
    original = httpx.AsyncClient

    def client(**kwargs):
        contexts.append(kwargs["verify"])
        assert kwargs["trust_env"] is False
        return original(**kwargs)

    monkeypatch.setattr("app.alert_desk.web.httpx.AsyncClient", client)

    def backend(request):
        calls.append(request)
        return httpx.Response(200, json={"message": "Check your email."})

    app = gateway(SECRET, configuration=configuration(),
                  transport=httpx.MockTransport(backend))
    with TestClient(app, base_url=ORIGIN, client=("127.0.0.1", 1234)) as browser:
        assert browser.get("/alerts").status_code == 403  # Missing verified edge source.
        bad = {"Origin": "https://attacker.test", "X-Real-IP": "192.0.2.1"}
        assert browser.post("/alerts/auth/magic", json={"email": "x@example.test"}, headers=bad).status_code == 403
        headers = {"Origin": ORIGIN, "X-Real-IP": "192.0.2.1"}
        # Invalid routes still count against this source, not every visitor.
        for _ in range(120):
            assert browser.post("/alerts/nonexistent", headers=headers).status_code == 404
        assert browser.post("/alerts/auth/magic", json={"email": "x@example.test"}, headers=headers).status_code == 429
        headers["X-Real-IP"] = "192.0.2.2"
        headers["X-Forwarded-For"] = "192.0.2.1"
        response = browser.post("/alerts/auth/magic", json={"email": "x@example.test"}, headers=headers)
        assert response.status_code == 200
        assert "Synthetic data only" not in browser.get("/alerts", headers=headers).text
        assert str(calls[-1].url) == PRIVATE + "/access/login/magic"
        assert calls[-1].headers["authorization"] == "Bearer " + SECRET
        assert "x-forwarded-for" not in calls[-1].headers
        assert all(isinstance(ctx, ssl.SSLContext) and ctx.check_hostname
                   and ctx.verify_mode == ssl.CERT_REQUIRED for ctx in contexts)
    with TestClient(app, base_url=ORIGIN, client=("192.0.2.2", 1234)) as outsider:
        assert outsider.get("/alerts", headers={"X-Real-IP": "127.0.0.1"}).status_code == 403


def test_mounted_api_separates_bearers_and_rejects_forwarded_source():
    settings = InternalRegistrationSettings(_env_file=None,
        connect_api_secret="r" * 48, tally_registration_signing_secret="t" * 48,
        registration_encryption_key=Fernet.generate_key().decode(),
        registration_api_allowed_ips="10.10.2.3")
    participant = private_api(object(), SECRET, allowed_ips=["10.10.2.3"])
    app = registration_api(settings, object(), participant_app=participant)
    def headers(secret):
        return {"Authorization": "Bearer " + secret}
    with TestClient(app, client=("10.10.2.3", 1234)) as caller:
        assert caller.get("/v1/alert-desk/case", headers=headers(SECRET)).status_code == 404
        assert caller.get("/v1/alert-desk/case", headers=headers("r" * 48)).status_code == 403
        assert caller.post("/v1/registrations/confirm", headers=headers(SECRET), json={"token": "invalid"}).status_code == 401
        assert caller.get("/v1/alert-desk-impostor", headers=headers(SECRET)).status_code == 401
        assert caller.get("/v1/alert-desk/missing", headers=headers(SECRET)).status_code == 404
    with TestClient(app, client=("10.10.2.4", 1234)) as outsider:
        forged = {**headers(SECRET), "X-Forwarded-For": "10.10.2.3"}
        assert outsider.get("/v1/alert-desk/case", headers=forged).status_code == 403


def test_gateway_launcher_drops_ambient_backend_secrets(tmp_path, monkeypatch):
    import importlib.util
    import json
    import os
    import sys
    from pathlib import Path

    import uvicorn

    path = Path('deploy/alert-desk-production/run_gateway.py')
    spec = importlib.util.spec_from_file_location('production_gateway_launcher', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    config = {
        'ENVIRONMENT': 'production', 'ALERT_DESK_PRODUCTION_ENABLED': 'true',
        'ALERT_DESK_PILOT_SECRET': SECRET,
        'ALERT_DESK_PUBLIC_ORIGIN': ORIGIN, 'ALERT_DESK_PRIVATE_ORIGIN': PRIVATE,
        'ALERT_DESK_PRIVATE_CA': certifi.where(), 'ALERT_DESK_TRUST_EDGE_IP': 'true',
    }
    private = tmp_path / 'gateway.json'
    private.write_text(json.dumps(config))
    private.chmod(0o600)
    monkeypatch.setattr(os, 'environ', {
        'SMVS_ALERT_DESK_CONFIG': str(private), 'PATH': os.environ['PATH'],
        'DB_PASSWORD': 'must-not-survive', 'SENDGRID_API_KEY': 'must-not-survive',
        'CONNECT_API_SECRET': 'must-not-survive', 'TALLY_SIGNING_SECRET': 'must-not-survive',
    })
    calls = []
    monkeypatch.setattr(sys, 'path', sys.path.copy())
    monkeypatch.setattr(uvicorn, 'run', lambda *a, **kw: calls.append((dict(os.environ), kw)))
    module.main()
    assert sys.path[0] == str(path.resolve().parents[2])
    env, options = calls[0]
    assert set(env) == set(config) | {'PATH'}
    assert options['host'] == '127.0.0.1' and options['proxy_headers'] is False
    assert options['access_log'] is False and options['port'] == 8014
    os.environ['SMVS_ALERT_DESK_CONFIG'] = str(private)
    private.chmod(0o644)
    with pytest.raises(RuntimeError, match='owner-only'):
        module.main()
