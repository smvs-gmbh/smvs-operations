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
    assert client.get("/alerts/7/original-data").status_code == 404
    with factory.begin() as session:
        grant = session.scalar(
            select(AlertDeskAccess).where(AlertDeskAccess.role == role)
        )
        grant.revoked_at = record.last_observed_at
    assert client.get("/alerts/1/original-data").status_code == 404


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
