from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.db.session import get_session
from app.domain.mapping import publish
from app.domain.models import CRMAgreement, CRMMah, ProductSourceRecord
from app.domain.obp_reports.contracts import report
from app.integration.artifacts.storage import utcnow
from app.portal.obp_report_routes import router
from tests.domain.test_mapping import datasets, seed


@pytest.fixture
def reporting(portal):
    _, factory = portal
    app = FastAPI()
    app.include_router(router)
    app.mount(
        "/portal-static",
        StaticFiles(directory="app/portal/static"),
        name="portal_static",
    )
    roles = {"is_nmvo": True, "is_admin": False}

    @app.middleware("http")
    async def user(request, call_next):
        request.state.portal_auth_enabled = True
        request.state.portal_user = SimpleNamespace(id=1, **roles)
        return await call_next(request)

    def session():
        with factory() as s:
            yield s

    app.dependency_overrides[get_session] = session
    with TestClient(app) as client:
        yield client, factory, roles


def data(factory, *, sai=True):
    source = datasets(sai_gtin="96385074") if not sai else datasets()
    source["Products"][0].update(
        {"OBP Id": "1451", "OBP Name": "Source OBP", "EMVS MAH Id": "emvs:test"}
    )
    publish(factory, *seed(factory, source), "synthetic-obp")


def mah(**kwargs):
    return CRMMah(
        name="CRM name",
        gln="1234567890128",
        created_at=utcnow(),
        updated_at=utcnow(),
        contract_status="unknown",
        **kwargs,
    )


def test_empty_report_and_staff_boundary(reporting):
    client, _, roles = reporting
    assert "No current product snapshot" in client.get("/reports/obp-contracts").text
    roles["is_nmvo"] = False
    assert client.get("/reports/obp-contracts").status_code == 403
    roles["is_nmvo"] = True
    assert client.get("/reports/obp-contracts?status=arbitrary").status_code == 422
    assert client.get("/reports/obp-contracts?detail=arbitrary").status_code == 422


def test_contract_assignment_filters_detail_and_sai_names(reporting):
    client, factory, _ = reporting
    data(factory)
    with factory.begin() as s:
        s.add(mah())
    page = client.get("/reports/obp-contracts")
    assert page.status_code == 200 and "No signed agreement linked" in page.text
    assert "Schweizer Inhaberin" in page.text and "WRONG NMVS MAH" not in page.text
    with factory() as s:
        result = report(s)
        group = result["groups"][0]
        assert group["status"] == "no_signed" and group["pmd_listed"] is None
        key = group["key"]
    detail = client.get("/reports/obp-contracts?detail=" + key)
    assert detail.status_code == 200 and "Schweizer Präparat" in detail.text
    assert "/products/1" in detail.text and "No agreement is linked" in detail.text
    assert (
        "No matching assignments"
        in client.get("/reports/obp-contracts?status=signed").text
    )
    assert (
        client.get("/reports/obp-contracts?status=signed&detail=" + key).status_code
        == 404
    )
    assert "Source OBP" in client.get("/reports/obp-contracts?q=4006381333931").text
    with factory.begin() as s:
        holder = s.scalar(select(CRMMah))
        s.add(
            CRMAgreement(
                contract_id="SIGNED-1",
                contractor="Synthetic contractor",
                status="Signed",
                mahs=[holder],
            )
        )
    with factory() as s:
        assert report(s)["groups"][0]["status"] == "signed"
    assert (
        "No matching assignments"
        in client.get("/reports/obp-contracts?status=no_signed").text
    )


def test_ambiguous_archived_and_missing_crm_gln(reporting):
    _, factory, _ = reporting
    data(factory)
    with factory() as s:
        assert report(s)["groups"][0]["reason"] == "No current CRM MAH with this GLN"
    with factory.begin() as s:
        s.add_all([mah(), mah()])
    with factory() as s:
        group = report(s)["groups"][0]
        assert group["status"] == "review" and group["mah"] is None
    with factory.begin() as s:
        s.scalars(select(CRMMah).order_by(CRMMah.id)).first().archived_at = utcnow()
    with factory() as s:
        assert report(s)["groups"][0]["status"] == "no_signed"


def test_no_sai_match_never_uses_nmvs_names_or_marks_missing_contract(reporting):
    client, factory, _ = reporting
    data(factory, sai=False)
    with factory.begin() as s:
        s.add(mah())
    with factory() as s:
        group = report(s)["groups"][0]
        assert (
            group["status"] == "review"
            and group["holder"] is None
            and group["gln"] is None
        )
    html = client.get("/reports/obp-contracts").text
    assert "WRONG NMVS NAME" not in html and "WRONG NMVS MAH" not in html


def test_parent_agreement_not_inherited_and_stale_sources_excluded(reporting):
    _, factory, _ = reporting
    data(factory)
    with factory.begin() as s:
        parent = mah()
        parent.gln = "other"
        s.add(parent)
        s.flush()
        child = mah(parent_company_id=parent.id)
        s.add(child)
        s.add(
            CRMAgreement(
                contract_id="PARENT-1",
                contractor="Synthetic contractor",
                status="Signed",
                mahs=[parent],
            )
        )
    with factory() as s:
        group = report(s)["groups"][0]
        assert group["status"] == "no_signed" and group["agreements"] == []
    with factory.begin() as s:
        s.scalar(select(ProductSourceRecord)).is_observed = 0
    with factory() as s:
        assert report(s)["product_count"] == 0 and report(s)["groups"] == []


def test_pmd_pair_presence_is_evidence_not_contract_and_missing_ids_require_review(
    reporting,
):
    from datetime import date

    from app.domain.obp_reports.models import OBPReportSnapshot

    _, factory, _ = reporting
    data(factory)
    with factory.begin() as s:
        s.add(
            OBPReportSnapshot(
                kind="pmd_ch",
                version=1,
                report_month=date(2026, 11, 1),
                filename="synthetic.csv",
                sha256="0" * 64,
                source_bytes=b"synthetic",
                imported_at=utcnow(),
                imported_by="fixture",
                data={
                    "rows": [
                        {
                            "[OBP ID]": "1451",
                            "[OBP Name]": "Source OBP",
                            "[EMVS MAH ID]": "emvs:test",
                            "[MAH Name]": "Different source legal entity",
                            "[MAH Country Code]": "NL",
                            **{
                                k: ""
                                for k in [
                                    "[OBP SPOC First name]",
                                    "[OBP SPOC Last Name]",
                                    "[OBP SPOC Email]",
                                    "[OBP SPOC Number]",
                                    "[OBP SPOC A First Name]",
                                    "[OBP SPOC A Last Name]",
                                    "[OBP SPOC A Email]",
                                    "[OBP SPOC A Number]",
                                ]
                            },
                        }
                    ]
                },
            )
        )
    with factory() as s:
        group = report(s)["groups"][0]
        assert group["pmd_listed"] is True and group["status"] == "review"
    with factory.begin() as s:
        s.add(mah())
        source = s.scalar(select(ProductSourceRecord))
        source.evidence = {**source.evidence, "OBP Id": ""}
    with factory() as s:
        group = report(s)["groups"][0]
        assert group["status"] == "review" and group["reason"] == "OBP ID not supplied"
