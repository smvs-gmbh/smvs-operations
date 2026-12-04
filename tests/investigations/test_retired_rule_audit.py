"""Automatic rules no longer require a full Pack Audit Trail; history stays intact."""

import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.domain.exceptions import rule_engine
from app.domain.models import ExceptionReview, ExceptionRule, ExceptionRuleRevision
from tests.investigations.test_exception_rules import save
from tests.investigations.test_generic_rule_actions import config
from tests.investigations.test_rules_workspace import database as workspace_database


@pytest.fixture
def database(tmp_path):
    yield from workspace_database.__wrapped__(tmp_path)


@pytest.mark.parametrize("legacy_action", ["complete_local", "complete_a7_repeat"])
def test_old_true_flag_is_inert_and_never_fetches_or_requires_audit(
    database, monkeypatch, legacy_action
):
    _, factory, ns = database
    cfg = {**config(), "action": legacy_action}
    identifier = save(factory, ns, configuration=cfg)
    legacy = {**cfg, "require_audit": True}
    with factory.begin() as s:
        s.get(ExceptionRule, identifier).configuration = legacy
        s.scalar(
            select(ExceptionRuleRevision).where(
                ExceptionRuleRevision.rule_id == identifier
            )
        ).configuration = legacy
    monkeypatch.setattr(
        rule_engine.repeat.repeat_evidence,
        "repeat_sequence",
        lambda *args: pytest.fail(
            "Automatic rules must not query Pack Audit Trail evidence."
        ),
    )
    with factory() as s:
        assert rule_engine.preview(s, ns, legacy)["eligible"] == 1
    assert rule_engine.run_one(factory, ns, identifier) == 1
    with factory() as s:
        decision = s.get(ExceptionReview, 1).resolution
        assert "require_audit" not in decision["rule_configuration"]
        assert decision["stored_rule_configuration"]["require_audit"] is True
        assert decision["retired_configuration_fields"] == ["require_audit"]
        assert "pack_audit_report_id" not in decision.get("evidence", {})
        assert s.get(ExceptionRule, identifier).configuration == legacy
        assert (
            s.scalar(
                select(ExceptionRuleRevision).where(
                    ExceptionRuleRevision.rule_id == identifier
                )
            ).configuration
            == legacy
        )


def test_saving_cleans_retired_setting_without_rewriting_old_revision(database):
    _, factory, ns = database
    identifier = save(factory, ns, configuration=config())
    legacy = {**config(), "require_audit": True}
    with factory.begin() as s:
        row = s.get(ExceptionRule, identifier)
        row.configuration = legacy
        s.scalar(
            select(ExceptionRuleRevision).where(
                ExceptionRuleRevision.rule_id == identifier
            )
        ).configuration = legacy
        rule_engine.save(
            s,
            ns,
            identifier,
            1,
            name=row.name,
            config=row.configuration,
            enabled=row.enabled,
            actor="Test operator",
        )
    with factory() as s:
        assert "require_audit" not in s.get(ExceptionRule, identifier).configuration
        assert (
            s.scalar(
                select(ExceptionRuleRevision).where(
                    ExceptionRuleRevision.rule_id == identifier,
                    ExceptionRuleRevision.version == 1,
                )
            ).configuration
            == legacy
        )


def test_switch_is_absent_and_legacy_form_parameter_is_ignored(database):
    app, factory, _ = database
    origin = "http://localhost:8021"
    with TestClient(app, base_url=origin, client=("127.0.0.1", 1234)) as client:
        html = client.get("/intelligence/exception-rules/new").text
        assert 'name="require_audit"' not in html and "Additional evidence" not in html
        response = client.post(
            "/intelligence/exception-rules/new/save",
            headers={"Origin": origin},
            data={
                "version": "0",
                "name": "Generic rule",
                "action": "complete_local",
                "closing_note": "Local completion only.",
                "conditions": json.dumps(config()["conditions"]),
                "intent": "save",
                "require_audit": "yes",
            },
            follow_redirects=False,
        )
        assert response.status_code == 303
    with factory() as s:
        row = s.scalar(select(ExceptionRule))
        assert not row.enabled and "require_audit" not in row.configuration
        assert s.get(ExceptionReview, 1) is None
