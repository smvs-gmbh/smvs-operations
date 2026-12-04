"""Owner-facing rule editing, ordered conflicts and immutable closure evidence."""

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
from tests.investigations.test_exception_rules import save
from tests.investigations.test_generic_rule_actions import config
from tests.investigations.test_generic_rule_actions import database as rule_database

BASE = "/intelligence/exception-rules"
ORIGIN = "http://localhost:8021"
HEADERS = {"Origin": ORIGIN}


@pytest.fixture
def database(tmp_path):
    yield from rule_database.__wrapped__(tmp_path)


def data(**changes):
    return {
        "version": "0",
        "name": "Generic local rule",
        "action": "complete_local",
        "conditions": json.dumps(config()["conditions"]),
        "closing_note": "Original local note.",
        "intent": "save",
        **changes,
    }


def test_no_mandatory_reason_or_visible_rule_versions(database):
    app, factory, _ = database
    with TestClient(app, base_url=ORIGIN, client=("127.0.0.1", 1234)) as c:
        html = c.get(BASE + "/new").text
        assert (
            "Configuration reason" not in html
            and "Save rule version" not in html
            and "migrated A7" not in html
        )
        assert "Add change note (optional)" in html and "Save changes" in html
        result = c.post(
            BASE + "/new/save", headers=HEADERS, data=data(), follow_redirects=False
        )
        assert result.status_code == 303
    with factory() as s:
        row = s.scalar(select(ExceptionRule))
        revision = s.scalar(select(ExceptionRuleRevision))
        assert (
            not row.enabled
            and row.version == 1
            and revision.actor
            and revision.created_at
        )
        assert revision.reason == "" and revision.configuration == row.configuration
        assert s.get(ExceptionReview, 1) is None


def test_review_activation_has_no_write_until_confirmed_and_edit_requires_confirmation(
    database,
):
    app, factory, _ = database
    with TestClient(app, base_url=ORIGIN, client=("127.0.0.1", 1234)) as c:
        result = c.post(
            BASE + "/new/save", headers=HEADERS, data=data(intent="review_activation")
        )
        assert result.status_code == 200 and "Activate this rule?" in result.text
        with factory() as s:
            assert s.scalar(select(func.count()).select_from(ExceptionRule)) == 0
        assert (
            c.post(
                BASE + "/new/save", headers=HEADERS, data=data(intent="activate")
            ).status_code
            == 422
        )
        result = c.post(
            BASE + "/new/save",
            headers=HEADERS,
            data=data(intent="activate", acknowledge="yes"),
            follow_redirects=False,
        )
        assert result.status_code == 303
        url = result.headers["location"].split("?")[0]
        result = c.post(
            url + "/save",
            headers=HEADERS,
            data=data(version="1", closing_note="Changed note."),
        )
        assert (
            result.status_code == 200
            and "Apply changes to this active rule?" in result.text
        )
        with factory() as s:
            assert (
                s.scalar(select(ExceptionRule)).configuration["closing_note"]
                == "Original local note."
            )
        result = c.post(
            url + "/save",
            headers=HEADERS,
            data={"version": "1", "intent": "pause"},
            follow_redirects=False,
        )
        assert result.status_code == 303
    with factory() as s:
        row = s.scalar(select(ExceptionRule))
        assert (
            not row.enabled
            and row.configuration["closing_note"] == "Original local note."
        )
        assert s.scalar(select(func.count()).select_from(ExceptionRuleRevision)) == 2


def test_order_reverses_competing_actions_and_preserves_progress(database):
    _, factory, ns = database
    first = save(factory, ns, configuration=config())
    second = save(factory, ns, configuration=config("mark_for_review"))
    with factory.begin() as s:
        row = s.get(ExceptionRule, second)
        row.cursor_id = 99999
        row.evaluations = 44
        rule_engine.reorder(
            s,
            ns,
            [{"id": second, "version": 1}, {"id": first, "version": 1}],
            actor="Order test",
        )
    with factory() as s:
        assert [r.id for r in rule_engine.ordered_rules(s, ns)] == [second, first]
        assert (
            s.get(ExceptionRule, second).cursor_id == 99999
            and s.get(ExceptionRule, second).evaluations == 44
        )
        assert rule_engine.preview(s, ns, config(), identifier=first)["eligible"] == 0
    assert rule_engine.run_one(factory, ns, first) == 0
    assert rule_engine.run_one(factory, ns, second) == 0
    assert rule_engine.run_one(factory, ns, second) == 1
    assert rule_engine.run_one(factory, ns, first) == 0
    with factory() as s:
        review = s.get(ExceptionReview, 1)
        assert review.status == "to_do"
        assert review.analysis["exception_rule"]["rule_id"] == second
        assert (
            review.analysis["exception_rule"]["precedence"]["strategy"]
            == "first_executable_by_execution_order"
        )


@pytest.mark.parametrize("kind", ["stale", "missing", "duplicate", "foreign"])
def test_invalid_or_stale_order_is_atomic(database, kind):
    _, factory, ns = database
    first = save(factory, ns, configuration=config())
    second = save(factory, ns, configuration=config("mark_for_review"))
    entries = [{"id": second, "version": 1}, {"id": first, "version": 1}]
    if kind == "stale":
        entries[1]["version"] = 0
    if kind == "missing":
        entries.pop()
    if kind == "duplicate":
        entries[1]["id"] = second
    if kind == "foreign":
        entries[1]["id"] = 999999
    with pytest.raises(rule_engine.repeat.PolicyChanged), factory.begin() as s:
        rule_engine.reorder(s, ns, entries, actor="Order test")
    with factory() as s:
        assert [r.id for r in rule_engine.ordered_rules(s, ns)] == [first, second]
        assert s.scalar(select(func.count()).select_from(ExceptionRuleRevision)) == 2


def test_order_route_checks_origin_and_optimistic_state(database):
    app, factory, ns = database
    first = save(factory, ns, configuration=config())
    second = save(factory, ns, configuration=config("mark_for_review"))
    payload = {
        "order": json.dumps([{"id": second, "version": 1}, {"id": first, "version": 1}])
    }
    with TestClient(app, base_url=ORIGIN, client=("127.0.0.1", 1234)) as c:
        assert c.post(BASE + "/order", data=payload).status_code == 403
        assert (
            c.post(
                BASE + "/order", headers=HEADERS, data=payload, follow_redirects=False
            ).status_code
            == 303
        )
        assert c.post(BASE + "/order", headers=HEADERS, data=payload).status_code == 409


def test_closure_criteria_and_comparison_values_survive_later_edits(database):
    app, factory, ns = database
    cfg = config()
    cfg["conditions"] = {
        "all": [
            cfg["conditions"],
            {
                "field": "sourceLocationID",
                "operator": "field_equals",
                "other_field": "packLastUpdateLocationID",
            },
        ]
    }
    identifier = save(factory, ns, configuration=cfg)
    assert rule_engine.run_one(factory, ns, identifier) == 1
    with factory() as s:
        original = s.get(ExceptionReview, 1).resolution.copy()
        leaf = original["conditions"][-1]
        assert (
            leaf["actual_value"] == leaf["comparison_value"]
            and leaf["comparison_value"]
        )
        assert original["rule_name"] == "Synthetic rule" and original["executed_at"]
    save(
        factory,
        ns,
        identifier=identifier,
        version=1,
        configuration={**cfg, "closing_note": "New note."},
    )
    with factory.begin() as s:
        record = s.get(NMVSException, 1)
        record.source_location_id = "CHANGED"
        record.payload_hash = "f" * 64
        record.evidence = {**record.evidence, "sourceLocationID": "CHANGED"}
    assert rule_engine.run_one(factory, ns, identifier) == 0
    with factory() as s:
        assert s.get(ExceptionReview, 1).resolution == original
        event = s.scalar(
            select(ExceptionReviewEvent).where(ExceptionReviewEvent.exception_id == 1)
        )
        assert event.after["resolution"] == original
    with TestClient(app, base_url=ORIGIN, client=("127.0.0.1", 1234)) as c:
        html = c.get("/exceptions/1/work-audit").text
        assert "Recorded rule decision" in html and "Expected value" in html
        assert original["closing_note"] in html and "New note." not in html


@pytest.mark.parametrize("value", [0, -1, True, "1", 2147483648])
def test_execution_order_validation(value):
    with pytest.raises(ValueError):
        rule_engine.configuration({**config(), "execution_order": value})


def test_save_without_changes_does_not_reset_progress_or_add_history(database):
    _, factory, ns = database
    identifier = save(factory, ns, configuration=config())
    with factory.begin() as s:
        row = s.get(ExceptionRule, identifier)
        row.cursor_id, row.evaluations, row.actions = 11, 50, 3
        saved = rule_engine.save(
            s,
            ns,
            row.id,
            row.version,
            name=row.name,
            config=row.configuration,
            enabled=row.enabled,
            actor="Synthetic operator",
        )
        assert saved.version == 1
        assert (saved.cursor_id, saved.evaluations, saved.actions) == (11, 50, 3)
    with factory() as s:
        assert s.scalar(select(func.count()).select_from(ExceptionRuleRevision)) == 1


@pytest.mark.parametrize(
    "action,closed,expected",
    [
        (None, True, "Complete locally"),
        ("complete_local", True, "Complete locally"),
        ("mark_for_review", False, "Mark for manual review"),
        (None, False, "Action not retained"),
    ],
)
def test_historical_action_label_uses_retained_completion_evidence(
    action, closed, expected
):
    from app.portal.routes import templates

    decision = {"rule_id": "historical-rule", "rule_configuration": {"action": action}}
    if closed:
        decision["resolved_at"] = "2026-11-01T12:00:00Z"
    html = templates.get_template("exception_rule_evidence.html").render(
        decision=decision
    )
    assert expected in html
    if closed:
        assert "Mark for manual review" not in html
    assert "Individual condition results were not retained" in html
