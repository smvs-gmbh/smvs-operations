from datetime import timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from app.alert_desk.test_workspace import create_workspace, fixture_database
from app.domain.investigations import hub_sync, pilot, rca
from app.domain.models import (
    AMSHubObservation,
    ExceptionReview,
    ExceptionReviewEvent,
    NMVSException,
)
from app.integration.sources.ams import Event, Investigation


@pytest.fixture
def store(tmp_path):
    engine, factory = fixture_database(tmp_path / "hub.db")
    create_workspace(factory)
    yield factory
    engine.dispose()


def configure(factory, enabled=True):
    with factory.begin() as session:
        hub_sync.configure(
            session, enabled=enabled, interval=300, actor="Portal user 1"
        )


def ready(factory):
    with factory.begin() as session:
        session.query(AMSHubObservation).filter(
            AMSHubObservation.exception_id.is_not(None)
        ).delete()


SETTINGS = SimpleNamespace(environment="test", ams_hub_environment="uat")


def test_default_disabled_policy_audit_and_production_separation(store):
    called = []
    assert hub_sync.tick(store, SETTINGS, lookup=lambda *a: called.append(a)) == []
    configure(store)
    with store() as session:
        assert (
            session.scalar(select(AMSHubObservation)).data["actor"] == "Portal user 1"
        )
    assert (
        hub_sync.tick(
            store,
            SimpleNamespace(environment="test", ams_hub_environment="prd"),
            lookup=lambda *a: called.append(a),
        )
        == []
    )
    assert not called


@pytest.mark.parametrize(
    "result",
    [
        Investigation("missing"),
        Investigation("unavailable", failure="timeout"),
        Investigation("available", alert_status="Open", parties=(("MAH", "Closed"),)),
        Investigation("available", alert_status=""),
        Investigation("available", alert_status="Closed-ish"),
    ],
)
def test_missing_unavailable_or_party_findings_never_close(store, result):
    configure(store)
    actions = hub_sync.tick(store, SETTINGS, lookup=lambda *a: result)
    assert actions and set(actions) == {"observed"}
    with store() as session:
        assert not session.scalar(
            select(ExceptionReview).where(ExceptionReview.status == "resolved")
        )
        assert session.scalar(
            select(AMSHubObservation).where(AMSHubObservation.exception_id.is_not(None))
        )


def test_closed_is_idempotent_retains_foreign_actor_and_does_not_release_packs(store):
    configure(store)
    result = Investigation(
        "available",
        "Closed",
        history=(
            Event(
                None,
                "End User",
                "DE-ORG",
                "Alert status · Closed",
                reason="Verified externally",
            ),
        ),
    )
    actions = hub_sync.tick(store, SETTINGS, lookup=lambda *a: result)
    assert actions and set(actions) == {"closed"}
    with store() as session:
        reviews = session.scalars(select(ExceptionReview)).all()
        assert len(reviews) == len(actions)
        for review in reviews:
            assert rca.is_closed(
                review, session.get(NMVSException, review.exception_id)
            )
            observation = session.get(
                AMSHubObservation, review.resolution["observation"]
            )
            assert observation.data["history"][0]["actor"] == "End User"
            assert observation.data["history"][0]["organisation"] == "DE-ORG"
        count = len(session.scalars(select(ExceptionReviewEvent)).all())
        from app.domain.models import AlertDeskCaseUpdate

        assert not session.scalar(select(AlertDeskCaseUpdate))
    ready(store)
    actions = hub_sync.tick(store, SETTINGS, lookup=lambda *a: result)
    assert set(actions) == {"observed"}
    with store() as session:
        assert len(session.scalars(select(ExceptionReviewEvent)).all()) == count


def test_hub_reopening_creates_review_task_and_missing_status_does_not(store):
    configure(store)
    hub_sync.tick(
        store, SETTINGS, lookup=lambda *a: Investigation("available", "Closed")
    )
    ready(store)
    hub_sync.tick(
        store,
        SETTINGS,
        lookup=lambda *a: Investigation("unavailable", failure="timeout"),
    )
    with store() as session:
        assert all(
            row.status == "resolved" for row in session.scalars(select(ExceptionReview))
        )
    ready(store)
    assert set(
        hub_sync.tick(
            store,
            SETTINGS,
            lookup=lambda *a: Investigation("available", "Under investigation"),
        )
    ) == {"reopened_for_review"}
    with store() as session:
        assert all(
            row.status == "to_do" and "reopened" in row.next_action
            for row in session.scalars(select(ExceptionReview))
        )


def test_source_and_policy_changes_during_http_do_not_close(store):
    configure(store)

    def change_source(settings, alert_id):
        with store.begin() as session:
            row = session.scalar(
                select(NMVSException).where(NMVSException.unique_alert_id == alert_id)
            )
            row.payload_hash = "changed-source"
        return Investigation("available", "Closed")

    assert set(hub_sync.tick(store, SETTINGS, lookup=change_source)) == {
        "source_changed"
    }
    ready(store)

    def disable(settings, alert_id):
        configure(store, False)
        return Investigation("available", "Closed")

    assert set(hub_sync.tick(store, SETTINGS, lookup=disable)) == {"policy_changed"}
    with store() as session:
        assert not session.scalar(
            select(ExceptionReview).where(ExceptionReview.status == "resolved")
        )


def test_polling_has_a_persistent_interval_and_closed_cases_remain_eligible(store):
    configure(store)
    calls = []

    def lookup(settings, identifier):
        calls.append(identifier)
        return Investigation("available", "Closed")

    hub_sync.tick(store, SETTINGS, lookup=lookup, limit=1)
    first = calls[0]
    hub_sync.tick(store, SETTINGS, lookup=lookup, limit=1)
    assert calls[1] != first
    with store.begin() as session:
        for row in session.scalars(
            select(AMSHubObservation).where(AMSHubObservation.exception_id.is_not(None))
        ):
            row.checked_at = pilot.now() - timedelta(hours=1)
    hub_sync.tick(store, SETTINGS, lookup=lookup, limit=20)
    assert calls.count(first) == 2
