import pytest
from sqlalchemy import select

from app.alert_desk.web import ACCESS_COOKIE
from app.domain.models import AlertDeskAccess, NMVSException
from tests.investigations.test_participant_login import (
    register,
    sign_in,
)

pytest_plugins = ["tests.investigations.test_participant_login"]

@pytest.mark.parametrize("role", ["mah", "end_user"])
def test_original_fields_are_scoped_redacted_and_keep_source_values(login, role):
    client, factory, _ = login
    with factory.begin() as session:
        record = session.get(NMVSException, 1)
        record.evidence = {
            **record.evidence,
            "eventMessage": "Die Packung wurde bereits deaktiviert.",
            "operationCode": "51320401",
            "providedExpiryDate": "2029-12-31",
            "storedExpiryDate": "2030-01-31",
            "productName": "Original NMVS name",
            "manualEntry": False,
            "organisationID": "OWN-ORG",
            "sourceLocationID": "OWN-LOCATION",
            "packLastUpdateLocationID": "OTHER-LOCATION-SECRET",
            "clientID": "CLIENT-SECRET",
            "futurePrivateField": "PRIVATE-UNKNOWN",
            "userAgent": "PRIVATE-AGENT",
        }
    assert client.get("/alerts/1/original-data").status_code == 404
    sign_in(client, login[2], email="mah@example.test" if role == "mah" else "end_user@example.test")
    register(client)
    case = client.get("/alerts/1")
    assert (
        "Alert explanation" in case.text
        and "Die Packung wurde bereits deaktiviert." in case.text
    )
    assert "Intelligence" not in case.text and "Original data →" in case.text
    assert "2029-12-31" in case.text and "2030-01-31" in case.text
    result = client.get("/alerts/1/original-data")
    assert result.status_code == 200
    assert "Original NMVS name" in result.text
    for forbidden in (
        "OTHER-LOCATION-SECRET",
        "CLIENT-SECRET",
        "PRIVATE-UNKNOWN",
        "PRIVATE-AGENT",
    ):
        assert forbidden not in result.text
    assert ("OWN-LOCATION" in result.text) == (role == "end_user")
    for forbidden in ("OTHER-LOCATION-SECRET", "CLIENT-SECRET", "PRIVATE-UNKNOWN", "PRIVATE-AGENT"):
        assert forbidden not in case.text
    assert "API field" in result.text and "API field" in case.text
    assert client.get("/alerts/7/original-data").status_code == 404
    with factory.begin() as session:
        grant = session.scalar(
            select(AlertDeskAccess).where(AlertDeskAccess.role == role)
        )
        grant.revoked_at = record.last_observed_at
    assert client.get("/alerts/1/original-data").status_code == 404


@pytest.mark.parametrize("role", ["mah", "end_user"])
@pytest.mark.parametrize("previous_market", ["CH", "DE", None])
def test_location_names_and_plu_ids_require_own_location_and_market(login, role, previous_market):
    client, factory, _ = login
    with factory.begin() as session:
        record = session.get(NMVSException, 1)
        own_id = record.source_location_id
        record.evidence = {**record.evidence,
            "packLastUpdateLocationID": own_id,
            "packLastUpdateMarket": previous_market,
            "packLastUpdateTimestamp": "2026-11-10T11:26:11+01:00",
        }
    sign_in(client, login[2], email="mah@example.test" if role == "mah" else "end_user@example.test")
    register(client)
    page = client.get("/alerts/1").text
    original = client.get("/alerts/1/original-data").text
    assert "🇨🇭" in page
    assert "2026-11-10 10:26:11 UTC" in page
    assert "2026-11-10T11:26:11+01:00" in original
    assert ("Test location" in page) == (role == "end_user")
    assert ("packLastUpdateLocationID" in original) == (role == "end_user" and previous_market == "CH")
    assert ("Yes · same location" in page) == (previous_market == "CH")
    assert ("No · different location" in page) == (previous_market == "DE")
    assert ("Unknown" in page) == (previous_market is None)


def test_source_message_is_escaped_and_footer_is_on_login_and_case(login):
    client, factory, _ = login
    with factory.begin() as session:
        record = session.get(NMVSException, 1)
        record.evidence = {
            **record.evidence,
            "eventMessage": '<script>alert("source")</script>',
        }
    page = client.get("/alerts/login").text
    assert "alerts@smvs-gmbh.ch" in page and "© 2026" in page and "Version " in page
    sign_in(client, login[2])
    register(client)
    page = client.get("/alerts/1").text
    assert '<script>alert("source")</script>' not in page and "&lt;script&gt;" in page
    assert client.get("/alerts/site-footer.css").status_code == 200
    client.cookies.delete(ACCESS_COOKIE)
    assert client.get("/alerts/1/original-data").status_code == 404


@pytest.mark.parametrize("role", ["mah", "end_user"])
def test_partial_demo_source_includes_retained_exception_fields_with_provenance(login, role):
    client, factory, _ = login
    with factory.begin() as session:
        record = session.get(NMVSException, 1)
        assert set(record.evidence) == {"attemptedOperation"}
        expected = {
            "uniqueAlertID": record.unique_alert_id,
            "errorCode": record.error_code,
            "productCode": record.product_code,
            "serialNumber": record.serial_number,
            "providedBatchNumber": record.provided_batch,
            "sourceMarket": record.source_market,
            "sourceBusinessProcess": record.business_process,
            "productCodeScheme": record.product_code_scheme,
        }
        before = dict(record.evidence)
    sign_in(client, login[2], email="mah@example.test" if role == "mah" else "end_user@example.test")
    register(client)
    response = client.get("/alerts/1/original-data")
    assert response.status_code == 200
    assert "Stored exception field" in response.text
    assert "original API payload is incomplete" in response.text
    for key, value in expected.items():
        assert key in response.text and value in response.text
    for forbidden in ("clientID", "userAgent", "organisationID", "sourceLocationID", "packLastUpdateLocationID"):
        assert forbidden not in response.text
    with factory() as session:
        assert session.get(NMVSException, 1).evidence == before


def test_raw_values_and_explicit_nulls_override_retained_values(login):
    from app.domain.investigations.source_data import original_projection

    _, factory, _ = login
    with factory() as session:
        record = session.get(NMVSException, 1)
        record.evidence = {
            "productCode": None,
            "serialNumber": "Raw-Case-Sensitive-Serial",
            "isIntermarket": False,
            "alertDateTime": "2026-11-27T11:26:11+01:00",
            "storedBatchNumber": {"private": "not-a-scalar"},
            "unknownPrivateField": "never publish",
        }
        projection = original_projection(record, "mah")
        assert projection["fields"]["productCode"] is None
        assert projection["fields"]["serialNumber"] == "Raw-Case-Sensitive-Serial"
        assert projection["fields"]["isIntermarket"] is False
        assert projection["fields"]["alertDateTime"] == "2026-11-27T11:26:11+01:00"
        assert not {"productCode", "serialNumber", "isIntermarket", "alertDateTime"} & set(projection["retained_fields"])
        assert "storedBatchNumber" not in projection["fields"]
        assert "unknownPrivateField" not in projection["fields"]
