import httpx
import pytest
from sqlalchemy import select

from app.core.db.models import ImportMutex
from app.domain.exceptions.mapping import MUTEX, publish_exceptions
from app.domain.models import CRMEndUser, LocalOrganisation
from app.integration.sources import ams
from app.portal.exception_routes import router
from tests.integration.exceptions.test_exceptions import NS, acquire, alert, page


@pytest.fixture
def exceptions_portal(portal):
    client, factory = portal
    client.app.include_router(router)
    with factory() as s:
        s.add(ImportMutex(import_key=MUTEX))
        s.commit()
    return client, factory


def test_empty_list_and_filter_validation(exceptions_portal):
    client, _ = exceptions_portal
    assert "No exceptions have been published" in client.get("/exceptions").text
    assert client.get("/exceptions?start=2026-10-10&end=2026-10-01").status_code == 422
    assert client.get("/exceptions/999").status_code == 404
    assert "No alerts or complete query days" in client.get("/exceptions/trends").text


def test_ams_hub_is_read_only_scoped_and_separate_from_local_rca(
    exceptions_portal, monkeypatch
):
    from types import SimpleNamespace
    from urllib.parse import parse_qs

    from app.core.config.settings import Settings
    from app.domain.models import ExceptionReview
    from app.portal import exception_routes

    client, factory = exceptions_portal
    publish_exceptions(factory, acquire(factory, [page([alert()])]), NS)
    base, token_url, scope = ams.ENDPOINTS["uat"]
    settings = Settings(
        db_name="smvs_operations",
        db_user="test",
        db_password="test",
        ams_hub_environment="uat",
        ams_uat_base_url=base,
        ams_uat_token_url=token_url,
        ams_uat_scope=scope,
        ams_uat_client_id="client",
        ams_uat_client_secret="secret",
    )
    monkeypatch.setattr(exception_routes, "get_settings", lambda: settings)
    requests = []
    scenario = "history"
    alert_id = "CH-test-001"

    def upstream(request):
        requests.append((request.method, str(request.url)))
        if str(request.url) == token_url:
            assert parse_qs(request.content.decode()) == {
                "client_id": ["client"], "client_secret": ["secret"],
                "scope": [scope], "grant_type": ["client_credentials"],
            }
            return httpx.Response(200, json={"access_token": "hidden-token"})
        assert request.headers["authorization"] == "Bearer hidden-token"
        if str(request.url) == f"{base}/api/v1.1/alerts/{alert_id}/details":
            if scenario == "missing":
                return httpx.Response(404)
            if scenario == "down":
                raise httpx.ConnectError("remote diagnostics")
            if scenario == "timeout":
                raise httpx.ReadTimeout("private transport diagnostics")
            return httpx.Response(200, json={
                "uniqueAlertId": alert_id if scenario != "wrong-id" else "OTHER",
                "status": "Closed", "obpInvestigationStatus": "RootCauseOnMySide",
            })
        assert str(request.url) == f"{base}/api/v1/investigations/{alert_id}/details"
        if scenario == "history-down":
            return httpx.Response(503)
        return httpx.Response(200, json={
            "uniqueAlertId": alert_id if scenario != "wrong-history-id" else "OTHER",
            "statuses": [],
            "actions": [{
                "timestamp": "2026-10-21T11:42:15+02:00",
                "organisationBusinessId": "1234",
                "alertStatusChange": {"newStatus": "Closed", "reasonText": "Issue fixed"},
                "message": {"messageText": "<script>remote message</script>"},
            }] if scenario == "history" else [],
        })

    def mock_client(**kwargs):
        return httpx.Client(transport=httpx.MockTransport(upstream), **kwargs)

    monkeypatch.setattr(
        ams, "httpx", SimpleNamespace(
            Client=mock_client,
            HTTPError=httpx.HTTPError,
            Timeout=httpx.Timeout,
            TimeoutException=httpx.TimeoutException,
        )
    )
    actor = None

    def staff(request):
        return actor

    monkeypatch.setattr(exception_routes, "rca_staff", staff)
    assert 'id="ams-hub"' not in client.get("/exceptions/1?ams=1").text
    assert requests == []
    assert client.get("/exceptions/1/ams-hub").status_code == 403

    actor = SimpleNamespace(is_nmvo=True)
    assert "Load AMS Hub investigation" in client.get("/exceptions/1").text
    assert 'id="ams-hub"' not in client.get("/exceptions").text
    assert requests == []

    detail = client.get("/exceptions/1?ams=1").text
    assert "Hub alert status</dt><dd><strong>Closed" in detail
    assert "View investigation history" in detail
    assert "hub-history" not in detail
    history = client.get("/exceptions/1/ams-hub").text
    assert "Root cause on my side" in history
    assert 'class="hub-history"' in history
    assert "<table" not in history
    assert "exception_tab" not in history
    assert "/ams-hub?nav_start=" in history
    assert "2026-10-21 09:42:15" in detail
    assert "Issue fixed" in history
    assert "&lt;script&gt;remote message&lt;/script&gt;" in history
    assert "hidden-token" not in detail
    assert [method for method, _ in requests] == ["POST", "GET", "GET"] * 2
    analysis = client.get("/exceptions/1/analysis?ams=1").text
    assert "Participant findings" in analysis and "SMVS decision" in analysis
    assert "Hub alert status" in analysis and '>Open</span>' in analysis
    with factory() as session:
        assert session.get(ExceptionReview, 1) is None

    for scenario, message in [
        ("empty", "No investigation history has been recorded"),
        ("missing", "This alert was not found"),
        ("down", "AMS Hub information is temporarily unavailable"),
        ("timeout", "AMS Hub did not respond within the allowed time"),
        ("wrong-id", "AMS Hub information is temporarily unavailable"),
        ("history-down", "The AMS Hub investigation history is unavailable"),
        ("wrong-history-id", "The AMS Hub investigation history is unavailable"),
    ]:
        response = client.get("/exceptions/1/ams-hub")
        assert response.status_code == 200 and message in response.text
        assert "Local case decisions remain separate" in response.text
        assert "private transport diagnostics" not in response.text
        if scenario in ("down", "timeout"):
            assert "Retry AMS Hub investigation" in response.text

    requests.clear()
    client.app.state.alert_desk_test_workspace = True
    assert 'id="ams-hub"' not in client.get("/exceptions/1?ams=1").text
    client.app.state.alert_desk_test_workspace = False
    settings.ams_uat_token_url = "https://wrong.example"
    assert "AMS Hub information is temporarily unavailable" in client.get("/exceptions/1?ams=1").text
    assert requests == []


def test_trends_and_drill_down_share_alert_and_country_filters(exceptions_portal):
    import re
    from html import unescape

    from app.domain.participants.mapping import MUTEX as participant_mutex
    from app.domain.participants.mapping import publish_participants
    from tests.domain.test_participants import source

    client, factory = exceptions_portal
    with factory.begin() as session:
        session.add(ImportMutex(import_key=participant_mutex))
    publish_participants(
        factory,
        source(
            factory,
            orgs=[
                {
                    "Organisation Id": "5",
                    "Organisation Name": "Test pharmacy in Liechtenstein",
                }
            ],
            locs=[{"Organisation Id": "5", "Location Id": "request-location"}],
        ),
        NS,
    )
    with factory.begin() as session:
        organisation = session.scalar(select(LocalOrganisation))
        session.add(
            CRMEndUser(
                name="Test pharmacy",
                organisation_id=organisation.id,
                profile={"country": "LIE"},
            )
        )
    publish_exceptions(
        factory,
        acquire(
            factory,
            [
                page(
                    [
                        alert("A2-IN-LI", sourceMarket="CH"),
                        alert("A3-IN-LI", errorCode="A3", sourceMarket="CH"),
                        alert("A7-IN-LI", errorCode="A7", sourceMarket="CH"),
                        alert("UNLINKED", organisationID=9, sourceLocationID="other"),
                    ]
                )
            ],
        ),
        NS,
    )
    response = client.get(
        "/exceptions/trends?start=2026-10-01&end=2026-10-31&alert_group=a2-a3&country=LI"
    )
    assert response.status_code == 200
    assert "2026-10, 2 alerts, 30 of 31 days fully covered" in response.text
    assert "Test pharmacy in Liechtenstein" in response.text
    assert "A7 · Pack already" not in response.text
    link = unescape(
        re.search(r'href="(/exceptions\?[^\"]+gtin14=[^\"]+)">', response.text)[1]
    )
    drill_down = client.get(link).text
    assert "A2-IN-LI" in drill_down and "A3-IN-LI" in drill_down
    assert "A7-IN-LI" not in drill_down and "UNLINKED" not in drill_down
    assert (
        client.get("/exceptions/trends?start=2024-01-01&end=2026-10-01").status_code
        == 200
    )


def test_list_detail_originals_and_context_are_safe_and_distinct(exceptions_portal):
    client, factory = exceptions_portal
    publish_exceptions(
        factory,
        acquire(factory, [page([alert(errorMessage="<script>unsafe</script>")])]),
        NS,
    )
    response = client.get("/exceptions?start=2026-10-01&end=2026-10-31")
    assert response.status_code == 200 and "CH-test-001" in response.text
    assert (
        "WRONG NMVS NAME" not in response.text
        and "&lt;script&gt;unsafe&lt;/script&gt;" in response.text
    )
    assert (
        "No exceptions"
        in client.get("/exceptions?start=2026-10-01&end=2026-10-31&q=%25").text
    )
    detail = client.get("/exceptions/1")
    assert (
        detail.status_code == 200
        and "Pack audit trail" in detail.text
        and "storedBatch" not in detail.text
    )
    assert detail.text.index('aria-label="Exception views"') < detail.text.index("<h1")
    assert "BAD" in detail.text and "Lot-001" in detail.text
    assert "request-location" in detail.text and "last-update-location" in detail.text
    assert "WRONG NMVS NAME" not in detail.text and "Root cause analysis" in detail.text
    raw = client.get("/exceptions/1/source")
    assert (
        raw.status_code == 200
        and "WRONG NMVS NAME" in raw.text
        and "Not an investigation action log" in raw.text
    )


def test_unresolved_date_visible_in_separate_filter(exceptions_portal):
    client, factory = exceptions_portal
    publish_exceptions(
        factory, acquire(factory, [page([alert(alertDateTime="unknown")])]), NS
    )
    assert "no valid source timestamp" in client.get("/exceptions").text
    text = client.get("/exceptions?date_quality=unresolved").text
    assert "CH-test-001" in text and "Date unresolved" in text


def test_intermarket_flag_and_source_market_filters_are_independent(exceptions_portal):
    client, factory = exceptions_portal
    publish_exceptions(
        factory,
        acquire(
            factory,
            [
                page(
                    [
                        alert("LOCAL", sourceMarket="CH", isIntermarket=True),
                        alert("FOREIGN", sourceMarket="DE", isIntermarket=None),
                    ]
                )
            ],
        ),
        NS,
    )
    base = "/exceptions?start=2026-10-01&end=2026-10-31"
    local = client.get(base + "&market=CH&intermarket=yes").text
    foreign = client.get(base + "&market=DE&intermarket=unset").text
    assert ">LOCAL</a>" in local and ">FOREIGN</a>" not in local
    assert ">FOREIGN</a>" in foreign and ">LOCAL</a>" not in foreign
    assert "No exceptions" in client.get(base + "&market=DE&intermarket=yes").text
    assert client.get(base + "&intermarket=unknown").status_code == 422


@pytest.mark.parametrize(
    "source_message", ["Packung bereits vernichtet.", "La boîte est déjà détruite."]
)
def test_english_interface_preserves_source_message_language(
    exceptions_portal, source_message
):
    client, factory = exceptions_portal
    publish_exceptions(
        factory, acquire(factory, [page([alert(errorMessage=source_message)])]), NS
    )
    for path in [
        "/exceptions?start=2026-10-01&end=2026-10-31",
        "/exceptions/1",
        "/exceptions/1/source",
    ]:
        response = client.get(path)
        assert response.status_code == 200
        assert '<html lang="en">' in response.text
        assert source_message in response.text
        assert "Main navigation" in response.text


def test_multiple_requesting_markets_are_or_filtered_and_survive_navigation(exceptions_portal):
    import re
    from html import unescape
    from urllib.parse import parse_qs, urlsplit

    client, factory = exceptions_portal
    records = [alert(f'MULTI-{i:03}', sourceMarket=('DE' if i < 42 else 'NL' if i < 47 else 'EU' if i < 49 else 'CH'), isIntermarket=None) for i in range(51)]
    publish_exceptions(factory, acquire(factory,[page(records)]), NS)
    base='/exceptions?start=2026-10-01&end=2026-10-31&work_status=all'
    response=client.get(base+'&market=DE,NL')
    assert response.status_code==200 and '47 matches' in response.text
    assert '>MULTI-050</a>' not in response.text and '>MULTI-048</a>' not in response.text
    selector=re.search(r'<select name="market"[^>]*>(.*?)</select>',response.text,re.DOTALL)
    assert selector and 'multiple' in selector.group(0)
    assert set(re.findall(r'<option value="([^"]+)" selected>',selector.group(1)))=={'DE','NL'}
    second=client.get(base+'&market=DE,NL&page=2')
    assert '47 matches' in second.text and 'MULTI-000' in second.text
    link=unescape(re.search(r'href="(/exceptions/\d+\?nav_start[^"]+)"',response.text).group(1))
    assert parse_qs(urlsplit(link).query)['market']==['DE,NL']
    detail=client.get(link)
    assert detail.status_code==200 and 'market=DE%2CNL' in detail.text
    repeated=client.get(base+'&market=DE&market=NL')
    assert repeated.status_code==200 and '47 matches' in repeated.text
    assert parse_qs(urlsplit(str(repeated.url)).query)['market']==['DE,NL']
    both=client.get(base+'&market=EU,NL')
    assert '7 matches' in both.text and 'EU · Hub/OBP' in both.text
    assert '51 matches' in client.get(base+'&market=').text
    assert '0 matches' in client.get(base+'&market=ZZ').text
    assert 'value="ZZ" selected' in client.get(base+'&market=ZZ').text
    assert client.get(base+'&market='+','.join('X'+str(i) for i in range(65))).status_code==422
    assert client.get(base+'&market=,,,').status_code==422


def test_imported_date_bounds_shortcuts_and_long_navigation(exceptions_portal):
    import re
    from datetime import UTC, date, datetime
    from html import unescape
    from urllib.parse import parse_qs, urlsplit

    from app.integration.sources.nmvs.exceptions.acquisition import ExceptionsAcquisition
    from app.portal.exception_dates import date_scope
    from tests.integration.exceptions.test_exceptions import Client

    client, factory = exceptions_portal
    # Outer bounds come from successful imports, including days with no alerts.
    # Deliberately retain a gap: bounds must not claim complete coverage.
    for first, last, records in [
        (datetime(2025, 1, 1, tzinfo=UTC), datetime(2025, 1, 15, tzinfo=UTC), []),
        (datetime(2026, 10, 1, tzinfo=UTC), datetime(2026, 10, 31, tzinfo=UTC),
         [alert('DATE-RANGE', sourceMarket='DE')]),
    ]:
        with factory() as session:
            run = ExceptionsAcquisition(Client([page(records)]), NS).run(session, first, last)[1].id
        publish_exceptions(factory, run, NS)
    with factory() as session:
        scope = date_scope(session, NS)
        assert scope['date_min'] == date(2025, 1, 1)
        assert scope['date_max'] == date(2026, 10, 31)
        assert [p[2].isoformat() for p in scope['date_presets']] == [
            '2026-10-01', '2026-08-01', '2025-11-01', '2025-01-01']
        assert date_scope(session, 'other-namespace')['date_min'] is None
    response = client.get('/exceptions?period=all&market=DE&work_status=all')
    assert response.status_code == 200 and '1 matches' in response.text
    assert parse_qs(response.url.query.decode())['start'] == ['2025-01-01']
    assert 'min="2025-01-01" max="2026-10-31"' in response.text
    assert 'Coverage may contain gaps.' in response.text
    link = unescape(re.search(r'href="(/exceptions/\d+\?nav_start[^\"]+)"', response.text)[1])
    assert parse_qs(urlsplit(link).query)['nav_start'] == ['2025-01-01']
    assert client.get(link).status_code == 200
    for route in ['/exceptions', '/exceptions/trends']:
        for period, expected in [('1', '2026-10-01'), ('3', '2026-08-01'), ('12', '2025-11-01'), ('all', '2025-01-01')]:
            result = client.get(route+'?period='+period+'&work_status=all')
            assert result.status_code == 200
            params = parse_qs(result.url.query.decode())
            assert params['start'] == [expected] and 'period' not in params
        clipped = client.get(route+'?start=2020-01-01&end=2099-01-01&market=DE')
        assert clipped.status_code == 200
        params = parse_qs(clipped.url.query.decode())
        assert params['start'] == ['2025-01-01'] and params['end'] == ['2026-10-31']
        assert params['market'] == ['DE']
    assert 'No imported exception period available.' not in response.text


def test_date_shortcuts_handle_leap_year_and_partial_history(exceptions_portal):
    from datetime import UTC, datetime
    from app.integration.sources.nmvs.exceptions.acquisition import ExceptionsAcquisition
    from app.portal.exception_dates import date_scope
    from tests.integration.exceptions.test_exceptions import Client

    _, factory = exceptions_portal
    with factory() as session:
        run = ExceptionsAcquisition(Client([page([])]), NS).run(
            session, datetime(2024, 2, 10, tzinfo=UTC), datetime(2024, 3, 31, tzinfo=UTC))[1].id
    publish_exceptions(factory, run, NS)
    with factory() as session:
        scope = date_scope(session, NS)
        assert str(scope['date_presets'][0][2]) == '2024-03-01'
        assert str(scope['date_presets'][1][2]) == '2024-02-10'


def test_pack_card_omits_duplicate_gtin_but_preserves_different_normalised_code(
    exceptions_portal,
):
    from app.domain.models import NMVSException

    client, factory = exceptions_portal
    publish_exceptions(factory, acquire(factory, [page([alert()])]), NS)
    with factory.begin() as s:
        record = s.scalar(select(NMVSException))
        identifier = record.id
        record.product_code = "04150101927563"
        record.product_code_scheme = "GTIN"
        record.gtin14 = record.product_code
    response = client.get(f"/exceptions/{identifier}")
    assert response.status_code == 200
    assert "<dt>GTIN14</dt>" not in response.text
    assert "Normalised GTIN14" not in response.text
    assert "04150101927563 / GTIN" in response.text
    with factory.begin() as s:
        s.get(NMVSException, identifier).product_code = "4150101927563"
    response = client.get(f"/exceptions/{identifier}")
    assert (
        "Normalised GTIN14" in response.text and "4150101927563 / GTIN" in response.text
    )
