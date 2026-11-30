"""Explicit PROD smoke fixtures must never replace or reveal business datasets."""

from datetime import timedelta
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.alert_desk.test_workspace import bind_fixture_sessions, create_workspace, fixture_database
from app.alert_desk.web import ACCESS_COOKIE
from app.alert_desk.web import create_app as gateway
from app.domain.investigations import access, audience, pilot, smoke, smoke_seed
from app.domain.investigations.pilot_api import create_app
from app.domain.models import (
    AlertDeskAccess,
    AlertDeskResponseRequest,
    CRMContact,
    CRMEndUser,
    CRMMah,
    CurrentPublication,
    NMVSException,
    ParticipantPublication,
    PortalUser,
    SAIHolder,
    SAIPackage,
    SAIPreparation,
)
from app.domain.pack_audit.service import record_signature
from app.portal import exception_queries as queries
from app.portal.collaboration_routes import access_directory
from app.portal.exception_routes import hub_context
from app.portal.queries import product_statement

SECRET = "synthetic-isolation-check-" * 3
EMAILS = {
    "mah_email": "reinhold.sojer@smvo.ch",
    "end_user_email": "nicolas.florin@smvo.ch",
}


@pytest.fixture
def dataset(tmp_path, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "development")
    engine, factory = fixture_database(tmp_path / "smoke.db")
    create_workspace(factory)
    with factory() as s:
        actor = s.scalar(select(PortalUser.id).where(PortalUser.handle == "fixture"))
        before = (
            queries.namespace(s),
            s.get(CurrentPublication, "product-batch").mapping_run_id,
            s.get(ParticipantPublication, "participants").mapping_run_id,
            queries.context(s)["exception_total"],
        )
    with factory.begin() as s:
        result = smoke_seed.create(s, actor_id=actor, **EMAILS)
    yield factory, actor, result, before
    engine.dispose()


def organisations(s, result):
    return s.get(CRMMah, result["mah_id"]), s.get(CRMEndUser, result["end_user_id"])


def test_additive_idempotent_seed_keeps_real_publications_and_sai(dataset):
    factory, actor, result, before = dataset
    with factory.begin() as s:
        assert (
            queries.namespace(s),
            s.get(CurrentPublication, "product-batch").mapping_run_id,
            s.get(ParticipantPublication, "participants").mapping_run_id,
            queries.context(s)["exception_total"],
        ) == before
        for model in [SAIHolder, SAIPackage, SAIPreparation]:
            assert s.scalar(select(func.count()).select_from(model)) == 1
        assert len(result["products"]) == 3 and len(result["exceptions"]) == 8
        # The actual default catalogue still has no synthetic packages/products.
        real_products = s.execute(
            product_statement(s.get(CurrentPublication, "product-batch"))
        ).all()
        assert not any("SMOKE" in str(row) for row in real_products)
        record = s.get(NMVSException, result["exceptions"][0]["id"])
        record.evidence = {**record.evidence, "retained_test_annotation": "keep me"}
    with factory.begin() as s:
        again = smoke_seed.create(s, actor_id=actor, **EMAILS)
        assert not again["created"] and again["exceptions"] == result["exceptions"]
        assert (
            s.get(NMVSException, result["exceptions"][0]["id"]).evidence[
                "retained_test_annotation"
            ]
            == "keep me"
        )
        assert (
            s.scalar(select(func.count()).select_from(AlertDeskAccess)) == 2
        )  # Original fixture only; seed grants none.
        assert (
            len(
                [
                    r
                    for r in access_directory(s)
                    if smoke.is_organisation(r["organisation"])
                ]
            )
            == 2
        )


def test_mah_and_location_scopes_stay_separate_and_keep_conditional_visibility(dataset):
    factory, actor, result, before = dataset
    with factory.begin() as s:
        mah, end_user = organisations(s, result)
        mah_alerts = set(
            s.scalars(
                access.cases(s, "mah", mah, before[0]).with_only_columns(
                    NMVSException.unique_alert_id
                )
            )
        )
        eu_alerts = set(
            s.scalars(
                access.cases(s, "end_user", end_user, before[0]).with_only_columns(
                    NMVSException.unique_alert_id
                )
            )
        )
        assert len(mah_alerts) == 5 and all(
            "A7" not in v and "A24" not in v for v in mah_alerts
        )
        assert len(eu_alerts) == 6 and "SMOKE-EMS-A24-01" in eu_alerts
        assert (
            "SMOKE-EMS-A24-FOREIGN" not in eu_alerts
            and "SMOKE-EMS-A3-CONTROL" not in eu_alerts
        )
        real_mah = s.scalar(select(CRMMah).where(CRMMah.id != mah.id))
        assert s.scalars(access.cases(s, "mah", real_mah, smoke.NAMESPACE)).all() == []
        record = s.scalar(
            select(NMVSException).where(
                NMVSException.unique_alert_id == "SMOKE-EMS-A24-01"
            )
        )
        s.add(
            AlertDeskResponseRequest(
                exception_id=record.id,
                role="mah",
                crm_organisation_id=mah.id,
                source_version=record.payload_hash,
                after_event_id=0,
                actor_id=actor,
                requested_at=pilot.now(),
                due_on=pilot.now().date(),
            )
        )
        s.flush()
        assert record.id in set(
            s.scalars(
                access.cases(s, "mah", mah, before[0]).with_only_columns(
                    NMVSException.id
                )
            )
        )


def test_smoke_never_calls_nmvs_or_hub_or_claims_sai(dataset, monkeypatch):
    factory, _, result, _ = dataset
    with factory() as s:
        record = s.get(NMVSException, result["exceptions"][0]["id"])
        view = queries.enriched(s, [record])[0]
        assert view["synthetic_smoke"] and "Demo Product" in view["name"]
        assert view["holder"] == "Effective Medicines Switzerland [SMOKE]"
        assert view["holder_id"] is None and "not SAI" in view["sai_status"]
        assert audience.organisation_for(s, record, None, "mah").id == result["mah_id"]
        # The source block applies even if someone changes the displayed scheme.
        record.product_code_scheme = "GTIN"
        with pytest.raises(ValueError, match="Synthetic"):
            record_signature(record)
        monkeypatch.setattr(
            "app.portal.exception_routes.ams.lookup",
            lambda *a: pytest.fail("Hub IO forbidden"),
        )
        request = SimpleNamespace(
            state=SimpleNamespace(portal_user=SimpleNamespace(is_nmvo=True)),
            query_params={"ams": "1"},
        )
        assert hub_context(request, record, load=True) == {}
        record.source_namespace = "real-nmvs-namespace"
        assert not smoke.is_record(record)


def test_public_smoke_case_and_list_are_marked_and_cannot_read_real_case(dataset):
    factory, actor, result, _ = dataset
    tokens = {}
    with factory.begin() as s:
        for role, crm in zip(
            ("mah", "end_user"), organisations(s, result), strict=True
        ):
            contact = s.get(CRMContact, crm.profile["alert_contact_ids"][0])
            grant, _ = access.issue(s, role, crm, contact, actor)
            token = ("m" if role == "mah" else "e") * 43
            grant.sent_at = pilot.now()
            grant.session_hash = pilot.digest(token)
            grant.session_expires_at = pilot.now() + timedelta(hours=1)
            tokens[role] = token
    bind_fixture_sessions(factory, SECRET)
    private = create_app(factory, SECRET)
    public = gateway(
        SECRET,
        public_origin="http://localhost:8014",
        transport=httpx.ASGITransport(app=private),
    )
    with TestClient(
        public, base_url="http://localhost:8014", client=("127.0.0.1", 1234)
    ) as client:
        client.cookies.set(ACCESS_COOKIE, tokens["mah"], path="/alerts")
        page = client.get("/alerts")
        assert page.status_code == 200 and "SMOKE TEST" in page.text
        target = result["exceptions"][0]["id"]
        page = client.get(f"/alerts/{target}")
        assert (
            page.status_code == 200
            and "SMOKE TEST" in page.text
            and "EMS Demo Product Alpha" in page.text
        )
        assert client.get("/alerts/1").status_code == 404
        foreign = next(
            v["id"]
            for v in result["exceptions"]
            if v["alert"] == "SMOKE-EMS-A24-FOREIGN"
        )
        # Every participant workspace uses the same navigation and smoke context,
        # including account pages whose context comes from the account API.
        import re

        for role in ("mah", "end_user"):
            client.cookies.set(ACCESS_COOKIE, tokens[role], path="/alerts")
            pages = [client.get(path) for path in ("/alerts", "/alerts/templates", "/alerts/account")]
            for page in pages:
                assert page.status_code == 200 and "SMOKE TEST" in page.text
                nav = re.search(r'<nav[^>]*aria-label="Alert Desk navigation"[^>]*>(.*?)</nav>', page.text, re.DOTALL).group(1)
                assert re.findall(r'>([^<>]+)</a>', nav) == ["My cases", "Completed by us", "Packs on hold", "All cases", "My templates", "My account"]
                assert '/alerts/portal.css' in page.text
                assert 'portal-workspace alert-desk-workspace' in page.text
            assert 'design/focused.css' not in pages[1].text
            assert pages[2].text.count('aria-current="page"') == 1
        client.cookies.set(ACCESS_COOKIE, tokens["end_user"], path="/alerts")
        assert client.get(f"/alerts/{foreign}").status_code == 404


def test_staff_smoke_overview_and_context_are_scoped_and_labelled(dataset, monkeypatch):
    from pathlib import Path

    from fastapi import FastAPI
    from fastapi.staticfiles import StaticFiles

    from app.core.db.session import get_session
    from app.portal.collaboration_routes import router as collaboration_router
    from app.portal.exception_routes import router as exception_router

    factory, actor_id, result, _ = dataset
    app = FastAPI()
    app.include_router(exception_router)
    app.include_router(collaboration_router)
    app.mount(
        "/portal-static",
        StaticFiles(directory=str(Path("app/portal/static").resolve())),
        name="portal_static",
    )
    actor = [SimpleNamespace(id=actor_id, is_admin=True, is_nmvo=True)]

    @app.middleware("http")
    async def identity(request, call_next):
        request.state.portal_user = actor[0]
        return await call_next(request)

    def session():
        with factory() as s:
            yield s

    app.dependency_overrides[get_session] = session
    monkeypatch.setattr("app.portal.collaboration_routes.pilot_enabled", lambda: True)
    with TestClient(app) as client:
        page = client.get("/workflows/alert-desk/smoke")
        assert page.status_code == 200 and "Synthetic data only" in page.text
        for item in result["products"]:
            assert item["name"] in page.text
        page = client.get("/exceptions/" + str(result["exceptions"][0]["id"]))
        assert page.status_code == 200 and "Synthetic product name" in page.text
        assert "Swiss product name · SAI" not in page.text
        assert "Smoke test cases" in page.text
        actor[0] = None
        assert client.get("/workflows/alert-desk/smoke").status_code == 403
