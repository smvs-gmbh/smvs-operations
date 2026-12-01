import base64
import csv
import io
from datetime import timedelta
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.core.db.models import ImportMutex
from app.core.db.session import get_session
from app.domain.models import CRMContact, CRMMah, PortalUser
from app.domain.obp_reports import service
from app.domain.obp_reports.directory import build
from app.domain.obp_reports.models import (
    OBPReportDraft,
    OBPReportReceipt,
    OBPReportSnapshot,
)
from app.integration.artifacts.storage import utcnow
from app.portal.obp_routes import router


def csv_file(kind="pmd_ch", *, overrides=None, duplicate=False, obp="1451"):
    values = {key: "" for key in service.HEADERS[kind]}
    values.update({"[OBP Name]": "Synthetic OBP", "[MAH Name]": "Synthetic MAH"})
    if kind == "pmd_ch":
        values.update(
            {
                "[OBP ID]": obp,
                "[EMVS MAH ID]": "xEmvsId:synthetic-mah",
                "[Market Code]": "CH",
                "[MAH Country Code]": "CH",
                "[OBP SPOC First name]": "Sam",
                "[OBP SPOC Email]": "sam@example.invalid",
            }
        )
    else:
        values.update(
            {
                "[OBP CP]": "90",
                "[OBP ORG ID]": obp,
                "[OBP Registration Country]": "Switzerland",
                "[MAH Registration Country]": "Switzerland",
                "[SPOC first name]": "Pat",
                "[SPOC email]": "pat@example.invalid",
            }
        )
    values.update(overrides or {})
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=service.HEADERS[kind])
    writer.writeheader()
    writer.writerow(values)
    if duplicate:
        writer.writerow(values)
    content = output.getvalue().encode("utf-8-sig")
    return {
        "filename": kind + ".csv",
        "content": base64.b64encode(content).decode(),
    }, content


def test_related_links_use_current_source_ids_and_unique_sai_gln(portal):
    from app.domain.mapping import publish
    from app.domain.models import CurrentPublication, ProductSourceRecord
    from app.domain.obp_reports.directory import related_scope
    from tests.domain.test_mapping import datasets, seed

    _, factory = portal
    data = datasets()
    data["Products"][0]["OBP Id"] = "1451"
    publish(factory, *seed(factory, data), "synthetic-nmvs")
    with factory.begin() as session:
        product = session.scalar(select(ProductSourceRecord))
        mah = CRMMah(
            name="Different CRM name",
            gln="1234567890128",
            created_at=utcnow(),
            updated_at=utcnow(),
            contract_status="unknown",
        )
        session.add(mah)
        session.flush()
        assert related_scope(session, product_id=product.id)[0] == {"1451"}
        assert related_scope(session, mah_id=mah.id)[0] == {"1451"}
        # Source identity and publication provenance constrain both entry points.
        product.is_observed = 0
        session.flush()
        assert related_scope(session, product_id=product.id)[0] == set()
        assert related_scope(session, mah_id=mah.id)[0] == set()
        product.is_observed = 1
        mah.gln = None
        session.flush()
        assert related_scope(session, mah_id=mah.id)[0] == set()
        mah.gln = "1234567890128"
        session.add(
            CRMMah(
                name="Duplicate",
                gln=mah.gln,
                created_at=utcnow(),
                updated_at=utcnow(),
                contract_status="unknown",
            )
        )
        session.flush()
        assert related_scope(session, mah_id=mah.id)[0] == set()
        publication = session.get(CurrentPublication, "product-batch")
        publication.source_namespace = "a-different-snapshot"
        session.flush()
        assert related_scope(session, product_id=product.id)[0] == set()


@pytest.fixture
def obp_portal(portal):
    from pathlib import Path

    _, factory = portal
    with factory.begin() as s:
        s.add(ImportMutex(import_key=service.MUTEX))
    app = FastAPI()
    app.include_router(router)
    app.mount(
        "/portal-static",
        StaticFiles(directory=Path("app/portal/static")),
        name="portal_static",
    )
    identity = {"id": 1, "is_admin": True, "is_nmvo": True}

    @app.middleware("http")
    async def staff(request, call_next):
        request.state.portal_auth_enabled = True
        request.state.portal_user = SimpleNamespace(
            email="fixture@example.invalid", **identity
        )
        return await call_next(request)

    def session():
        with factory() as s:
            yield s

    app.dependency_overrides[get_session] = session
    with TestClient(
        app, base_url="http://localhost", client=("127.0.0.1", 1234)
    ) as client:
        yield client, factory, identity


def preview(client, files=None, month="2026-11"):
    response = client.post(
        "/imports/obp-reports/preview",
        json={"report_month": month, "files": files or [csv_file()[0]]},
        headers={"Origin": "http://localhost"},
    )
    assert response.status_code == 200, response.text
    return response.json()["preview_url"]


def confirm(client, url):
    return client.post(
        url + "/confirm",
        data={"confirm": "yes"},
        headers={"Origin": "http://localhost"},
        follow_redirects=False,
    )


def test_preview_confirm_directory_and_original_file_keep_crm_separate(obp_portal):
    client, factory, _ = obp_portal
    first, raw = csv_file()
    second, _ = csv_file("portal")
    url = preview(client, [first, second])
    assert "No EMVO reports imported" in client.get("/obps").text
    page = client.get(url)
    assert page.status_code == 200 and "current directory has not changed" in page.text
    assert confirm(client, url).status_code == 303
    page = client.get("/obps")
    assert page.status_code == 200 and "Synthetic OBP" in page.text
    detail = client.get("/obps/org:1451")
    assert "sam@example.invalid" in detail.text and "pat@example.invalid" in detail.text
    assert "CH PMD MAHs" in detail.text and "OBP Portal MAHs" in detail.text
    assert "xEmvsId:synthetic-mah" in client.get("/obps?view=mahs").text
    assert client.get("/imports/obp-reports/source/pmd_ch").content == raw
    with factory() as s:
        assert s.scalar(select(func.count()).select_from(OBPReportSnapshot)) == 2
        assert s.scalar(select(func.count()).select_from(OBPReportDraft)) == 0
        for model in [CRMContact, CRMMah, PortalUser]:
            assert s.scalar(select(func.count()).select_from(model)) == 0
        receipt = s.scalar(select(OBPReportReceipt))
        assert "sam@example.invalid" not in str(receipt.metadata_json)
        assert len(receipt.metadata_json["reports"]) == 2


def test_cp_is_never_joined_as_org_id_and_duplicates_do_not_inflate_relationships(
    obp_portal,
):
    client, factory, _ = obp_portal
    a, _ = csv_file(duplicate=True)
    b, _ = csv_file("portal", overrides={"[OBP CP]": "1451", "[OBP ORG ID]": ""})
    url = preview(client, [a, b])
    assert "1 exact duplicate" in client.get(url).text
    assert confirm(client, url).status_code == 303
    with factory() as s:
        entries, mahs = build(service.current(s))
        assert set(entries) == {"org:1451", "cp:1451"}
        assert entries["org:1451"]["sources"] == {"pmd_ch"}
        assert len(mahs) == 1
    assert "No matching organisation ID" in client.get("/obps/org:1451").text
    assert "CP-only portal entry" in client.get("/obps/cp:1451").text


def test_latest_replacement_duplicate_replay_and_stale_preview_are_safe(obp_portal):
    client, factory, _ = obp_portal
    original = preview(client)
    stale = preview(client)
    assert confirm(client, original).status_code == 303
    assert confirm(client, stale).status_code == 409
    assert (
        confirm(client, original).status_code == 409
    )  # Consumed preview cannot publish again.
    duplicate = preview(client)
    assert confirm(client, duplicate).status_code == 303
    with factory() as s:
        assert s.get(OBPReportSnapshot, "pmd_ch").version == 1
    changed, _ = csv_file(overrides={"[OBP SPOC Email]": "replacement@example.invalid"})
    next_month = preview(client, [changed], month="2026-12")
    assert confirm(client, next_month).status_code == 303
    detail = client.get("/obps/org:1451").text
    assert (
        "replacement@example.invalid" in detail and "sam@example.invalid" not in detail
    )
    with factory() as s:
        assert s.get(OBPReportSnapshot, "pmd_ch").version == 2
        assert s.scalar(select(func.count()).select_from(OBPReportSnapshot)) == 1
    response = client.post(
        "/imports/obp-reports/preview",
        json={"report_month": "2026-11", "files": [csv_file()[0]]},
        headers={"Origin": "http://localhost"},
    )
    assert response.status_code == 422


def test_invalid_second_file_cannot_replace_either_current_snapshot(obp_portal):
    client, factory, _ = obp_portal
    good = preview(client, [csv_file()[0], csv_file("portal")[0]])
    assert confirm(client, good).status_code == 303
    bad, _ = csv_file("portal")
    bad["content"] = base64.b64encode(b"invalid,csv\nx,y").decode()
    response = client.post(
        "/imports/obp-reports/preview",
        json={
            "report_month": "2026-12",
            "files": [csv_file(overrides={"[MAH Name]": "Changed"})[0], bad],
        },
        headers={"Origin": "http://localhost"},
    )
    assert response.status_code == 422
    with factory() as s:
        assert all(v.version == 1 for v in service.current(s).values())


def test_staff_roles_csrf_preview_owner_and_required_confirmation(obp_portal):
    client, factory, identity = obp_portal
    assert client.post("/imports/obp-reports/preview", json={}).status_code == 403
    url = preview(client)
    identity["id"] = 2
    assert client.get(url).status_code == 404
    assert confirm(client, url).status_code == 409
    identity["id"] = 1
    identity["is_admin"] = False
    assert client.get("/obps").status_code == 200
    assert client.get("/imports/obp-reports").status_code == 403
    assert confirm(client, url).status_code == 403
    identity["is_admin"] = True
    identity["is_nmvo"] = False
    assert client.get("/obps").status_code == 403
    assert client.get("/imports/obp-reports").status_code == 200
    identity["is_nmvo"] = True
    assert (
        client.post(
            url + "/confirm",
            data={},
            headers={
                "Origin": "http://localhost",
                "Content-Type": "application/x-www-form-urlencoded",
            },
        ).status_code
        == 422
    )
    with factory() as s:
        assert not service.current(s)


def test_expiry_cleanup_cancel_and_escaped_source_values(obp_portal):
    client, factory, _ = obp_portal
    url = preview(
        client, [csv_file(overrides={"[OBP Name]": "<script>unsafe</script>"})[0]]
    )
    assert "&lt;script&gt;" in client.get(url).text
    assert confirm(client, url).status_code == 303
    assert "<script>unsafe</script>" not in client.get("/obps").text
    abandoned = preview(client)
    with factory.begin() as s:
        row = s.scalar(select(OBPReportDraft))
        row.expires_at = utcnow() - timedelta(seconds=1)
    assert client.get(abandoned).status_code == 404
    assert service.purge_drafts(factory) == 1
    cancelled = preview(client)
    assert (
        client.post(
            cancelled + "/cancel",
            headers={"Origin": "http://localhost"},
            follow_redirects=False,
        ).status_code
        == 303
    )
    with factory() as s:
        assert s.scalar(select(func.count()).select_from(OBPReportDraft)) == 0
        assert s.get(OBPReportSnapshot, "pmd_ch").version == 1


def test_unknown_and_non_ch_formats_rejected():
    with pytest.raises(service.ReportError):
        service.parse_report(b"a,a\nx,y")
    file, _ = csv_file(overrides={"[Market Code]": "DE"})
    with pytest.raises(service.ReportError, match="only Market Code CH"):
        service.parse_report(base64.b64decode(file["content"]))
    with pytest.raises(service.ReportError):
        service.report_month("2026-13")
    with pytest.raises(service.ReportError):
        service.report_month("2099-01")
