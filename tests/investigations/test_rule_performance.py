"""Bounded catch-up, conservative SQL selection and recent-source responsiveness."""

from datetime import UTC, datetime, timedelta
from threading import Event

import pytest
from sqlalchemy import func, select

from app.domain.exceptions import rule_engine as rules
from app.domain.models import (
    ExceptionReview,
    ExceptionReviewEvent,
    ExceptionRule,
    NMVSException,
)
from tests.investigations.test_exception_rules import database as source_database
from tests.investigations.test_exception_rules import save


@pytest.fixture
def database(tmp_path):
    yield from source_database.__wrapped__(tmp_path)


def config(tree=None, action="complete_local"):
    return {
        "action": action,
        "conditions": tree
        or {"field": "errorCode", "operator": "equals", "value": "A52"},
        "closing_note": "Local processing completed under the configured policy."
        if action == "complete_local"
        else "",
    }


def clone(session, identifier, *, code="A52", observed=None):
    original = session.get(NMVSException, 1)
    values = {
        column.name: getattr(original, column.name)
        for column in NMVSException.__table__.columns
        if column.name != "id"
    }
    values.update(
        id=identifier,
        alert_key=f"perf-{identifier}",
        unique_alert_id=f"PERF-{identifier}",
        error_code=code,
        evidence={
            **original.evidence,
            "errorCode": code,
            "uniqueAlertID": f"PERF-{identifier}",
        },
    )
    if observed is not None:
        values["last_observed_at"] = observed
    row = NMVSException(**values)
    session.add(row)
    return row


def test_sql_prefilter_skips_unrelated_history_and_keeps_full_evidence_check(database):
    _, factory, ns = database
    with factory.begin() as s:
        for identifier in range(100, 305):
            clone(s, identifier, code="A3")
        clone(s, 1000)
        bad = clone(s, 1001)
        bad.evidence = {**bad.evidence, "sourceMarket": "INCONSISTENT"}
    rule_id = save(factory, ns, configuration=config())
    assert rules.run_one(factory, ns, rule_id) == 1
    with factory() as s:
        assert s.get(ExceptionRule, rule_id).evaluations == 2
        assert s.get(ExceptionReview, 1000).status == "resolved"
        assert s.get(ExceptionReview, 1001) is None


def test_recent_lane_handles_new_and_changed_old_rows_before_backlog(
    database, monkeypatch
):
    _, factory, ns = database
    monkeypatch.setattr(rules, "BATCH_SIZE", 2)
    now = datetime.now(UTC).replace(tzinfo=None)
    with factory.begin() as s:
        for identifier in range(100, 110):
            clone(s, identifier, observed=now - timedelta(days=1))
        clone(s, 10000, observed=now)
        # A newly changed older source record also receives the recent lane.
        s.get(NMVSException, 105).last_observed_at = now + timedelta(seconds=1)
    rule_id = save(factory, ns, configuration=config())
    assert rules.run_pending(factory, max_batches=1) == 4
    with factory() as s:
        assert s.get(ExceptionReview, 10000).status == "resolved"
        assert s.get(ExceptionReview, 105).status == "resolved"
        assert s.get(ExceptionRule, rule_id).cursor_id == 101
        assert s.get(ExceptionReview, 102) is None
    assert rules.run_pending(factory, max_batches=20) == 7
    assert rules.run_pending(factory, max_batches=20) == 0
    with factory() as s:
        assert s.scalar(select(func.count()).select_from(ExceptionReviewEvent)) == 11


def test_unsupported_or_branch_is_not_filtered_out(database):
    _, factory, ns = database
    tree = {
        "any": [
            {"field": "errorCode", "operator": "equals", "value": "A52"},
            {"field": "serialNumber", "operator": "contains", "value": "DEMO"},
        ]
    }
    with factory.begin() as s:
        row = s.get(NMVSException, 1)
        row.serial_number = "DEMO-SERIAL"
        row.evidence = {**row.evidence, "serialNumber": "DEMO-SERIAL"}
    save(factory, ns, configuration=config(tree))
    assert rules.run_pending(factory) >= 1
    with factory() as s:
        assert s.get(ExceptionReview, 1).status == "resolved"


def test_review_action_uses_original_values_without_retained_column_filter(database):
    _, factory, ns = database
    with factory.begin() as s:
        row = s.get(NMVSException, 1)
        row.error_code = "A7"
        row.evidence = {**row.evidence, "errorCode": "A52"}
    save(factory, ns, configuration=config(action="mark_for_review"))
    assert rules.run_pending(factory) == 1
    with factory() as s:
        assert s.get(ExceptionReview, 1).status == "to_do"


def test_budget_restarts_with_oldest_served_rule_and_preserves_precedence(database):
    _, factory, ns = database
    first = save(factory, ns, configuration=config())
    later = save(factory, ns, configuration=config(action="mark_for_review"))
    with factory.begin() as s:
        clone(s, 1000)
        s.get(ExceptionRule, first).last_tick_at = datetime.now(UTC).replace(
            tzinfo=None
        )
    # Later rule is served first but must defer to the earlier executable policy.
    assert rules.run_pending(factory, max_batches=1) == 0
    with factory() as s:
        assert s.get(ExceptionRule, later).last_tick_at is not None
        assert s.get(ExceptionReview, 1000) is None
    assert rules.run_pending(factory, max_batches=1) == 1
    with factory() as s:
        assert s.get(ExceptionReview, 1000).resolution["rule_id"] == first


def test_shutdown_and_time_limits_do_not_start_unbounded_work(database):
    _, factory, ns = database
    rule_id = save(factory, ns, configuration=config())
    stop = Event()
    stop.set()
    assert rules.run_pending(factory, stop=stop) == 0
    assert rules.run_pending(factory, time_budget=0) == 0
    with factory() as s:
        assert s.get(ExceptionRule, rule_id).last_tick_at is None
