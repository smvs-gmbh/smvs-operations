"""Generic action semantics, migration and cross-batch priority."""

import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.domain.exceptions import rule_engine
from app.domain.models import (
    ExceptionReview,
    ExceptionReviewEvent,
    ExceptionRule,
    ExceptionRuleRevision,
    NMVSException,
)
from tests.investigations.test_exception_rules import database as rule_database
from tests.investigations.test_exception_rules import save


@pytest.fixture
def database(tmp_path):
    yield from rule_database.__wrapped__(tmp_path)


def config(
    action="complete_local",
    code="A7",
    note="Local processing completed. AMS Hub status unchanged.",
):
    return {
        "action": action,
        "conditions": {
            "all": [
                {"field": "errorCode", "operator": "equals", "value": code},
                {"field": "uniqueAlertID", "operator": "equals", "value": "DEMO-A2-1"},
            ]
        },
        "require_audit": False,
        "closing_note": note if action == "complete_local" else "",
    }


@pytest.mark.parametrize("code", ["A7", "A54", "A2"])
def test_action_is_independent_of_alert_type_and_preserves_source(database, code):
    _, factory, ns = database
    with factory.begin() as s:
        r = s.get(NMVSException, 1)
        r.error_code = code
        r.evidence = {**r.evidence, "errorCode": code}
        source = r.evidence.copy()
    identifier = save(factory, ns, configuration=config(code=code))
    assert rule_engine.run_one(factory, ns, identifier) == 1
    assert rule_engine.run_one(factory, ns, identifier) == 0
    with factory() as s:
        review = s.get(ExceptionReview, 1)
        assert review.status == "resolved"
        assert s.get(NMVSException, 1).evidence == source
        assert review.resolution["basis"] == "configured_local_completion"
        assert review.resolution["closing_note"] == config()["closing_note"]
        assert review.resolution["closure_target"] == "local"
        assert not review.resolution["hub_status_changed"]
        assert not review.resolution["pack_state_changed"]
        event = s.scalar(
            select(ExceptionReviewEvent).where(ExceptionReviewEvent.exception_id == 1)
        )
        assert event.after["resolution"] == review.resolution


@pytest.mark.parametrize(
    "first_action,second_action",
    [
        ("mark_for_review", "complete_local"),
        ("complete_local", "mark_for_review"),
        ("complete_local", "complete_local"),
    ],
)
def test_first_executable_rule_wins_even_if_later_worker_runs_first(
    database, first_action, second_action
):
    _, factory, ns = database
    first = save(factory, ns, configuration=config(first_action, note="FIRST note"))
    later = save(factory, ns, configuration=config(second_action, note="LATER note"))
    # Simulate independent scan positions; later must defer even before first writes.
    with factory.begin() as s:
        s.get(ExceptionRule, first).cursor_id = 100000
    assert rule_engine.run_one(factory, ns, later) == 0
    with factory() as s:
        result = rule_engine.preview(s, ns, config(second_action), identifier=later)
        assert (
            result["eligible"] == 0 and "Earlier rule" in result["samples"][0]["reason"]
        )
        assert s.get(ExceptionReview, 1) is None
    assert rule_engine.run_one(factory, ns, first) == 0  # wraps earlier cursor
    assert rule_engine.run_one(factory, ns, first) == 1
    assert rule_engine.run_one(factory, ns, later) == 0
    assert rule_engine.run_one(factory, ns, later) == 0
    with factory() as s:
        review = s.get(ExceptionReview, 1)
        assert review.status == (
            "resolved" if first_action == "complete_local" else "to_do"
        )
        payload = (
            review.resolution
            if review.resolution
            else review.analysis["exception_rule"]
        )
        assert payload["rule_id"] == first
        if first_action == "complete_local":
            assert payload["closing_note"] == "FIRST note"
        assert s.scalar(select(func.count()).select_from(ExceptionReviewEvent)) == 1


def test_paused_or_nonmatching_earlier_rule_does_not_block(database):
    _, factory, ns = database
    save(factory, ns, configuration=config(), enabled=False)
    save(factory, ns, configuration=config(code="A54"))
    later = save(factory, ns, configuration=config())
    assert rule_engine.run_one(factory, ns, later) == 1


def test_a7_conversion_preserves_scope_progress_and_original_revision(database):
    _, factory, ns = database
    identifier = save(
        factory,
        ns,
        configuration={
            "action": "complete_a7_repeat",
            "conditions": config()["conditions"],
            "require_audit": False,
            "closing_note": "Original note",
        },
    )
    with factory.begin() as s:
        r = s.get(ExceptionRule, identifier)
        r.cursor_id = 8
        r.evaluations = 22
        r.actions = 3
        old = r.configuration.copy()
        assert rule_engine.migrate_local_actions(s, actor="Migration test") == [
            identifier
        ]
    with factory() as s:
        r = s.get(ExceptionRule, identifier)
        assert (
            r.configuration["action"] == "complete_local"
            and r.version == 2
            and r.enabled
        )
        assert (r.cursor_id, r.evaluations, r.actions) == (8, 22, 3)
        assert r.configuration["closing_note"] == "Original note"
        assert (
            s.scalar(
                select(ExceptionRuleRevision).where(
                    ExceptionRuleRevision.rule_id == identifier,
                    ExceptionRuleRevision.version == 1,
                )
            ).configuration
            == old
        )
        valid = s.get(NMVSException, 1)
        assert rule_engine.assess(s, valid, None, r.configuration)[0]
        valid.serial_number = None
        assert not rule_engine.assess(s, valid, None, r.configuration)[0]
    with factory.begin() as s:
        assert rule_engine.migrate_local_actions(s, actor="Migration test") == []


@pytest.mark.parametrize(
    "change",
    [
        {"closing_note": ""},
        {"closing_note": "  "},
        {"action": "close_hub"},
        {"action": "complete_a54_ppd"},
    ],
)
def test_unqualified_hub_action_and_invalid_local_note_are_rejected(change):
    with pytest.raises(ValueError):
        rule_engine.configuration({**config(), **change})


def test_editor_has_generic_actions_and_keeps_invalid_input(database):
    app, factory, _ = database
    origin = "http://localhost:8021"
    with TestClient(app, base_url=origin, client=("127.0.0.1", 1234)) as c:
        page = c.get("/intelligence/exception-rules/new").text
        assert "Complete locally" in page and "unavailable pending IQE" in page
        assert 'value="complete_a7_repeat"' not in page
        result = c.post(
            "/intelligence/exception-rules/new/save",
            headers={"Origin": origin},
            data={
                "name": "Keep my A54 draft",
                "action": "complete_local",
                "conditions": json.dumps(config(code="A54")["conditions"]),
                "version": "0",
                "reason": "Approved local processing scope",
                "closing_note": "",
            },
        )
        assert result.status_code == 422 and "Keep my A54 draft" in result.text
        assert '"value": "A54"' in result.text
    with factory() as s:
        assert s.scalar(select(func.count()).select_from(ExceptionRule)) == 0


def test_action_and_audit_failure_roll_back_together(database, monkeypatch):
    _, factory, ns = database
    identifier = save(factory, ns, configuration=config())
    real_save = rule_engine.reviews.save

    def fail_after_save(*args, **kwargs):
        real_save(*args, **kwargs)
        args[0].flush()
        raise RuntimeError("Synthetic transaction failure")

    monkeypatch.setattr(rule_engine.reviews, "save", fail_after_save)
    with pytest.raises(RuntimeError):
        rule_engine.run_one(factory, ns, identifier)
    with factory() as s:
        assert s.get(ExceptionReview, 1) is None
        assert s.scalar(select(func.count()).select_from(ExceptionReviewEvent)) == 0
        assert s.get(ExceptionRule, identifier).actions == 0
        assert s.get(ExceptionRule, identifier).cursor_id == 0
