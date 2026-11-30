import pytest
from sqlalchemy import select

from app.alert_desk.web import ACCESS_COOKIE
from app.domain.models import AlertDeskAccess, NMVSException
from tests.investigations.test_participant_login import (
    register,
    setup_session,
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
    setup_session(client, factory, role=role)
    assert client.get("/alerts/1/original-data").status_code == 404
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
    setup_session(client, factory, role=role)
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
    setup_session(client, factory)
    register(client)
    page = client.get("/alerts/1").text
    assert '<script>alert("source")</script>' not in page and "&lt;script&gt;" in page
    assert client.get("/alerts/site-footer.css").status_code == 200
    client.cookies.delete(ACCESS_COOKIE)
    assert client.get("/alerts/1/original-data").status_code == 404
