from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from app.domain.exceptions.completion import summary


def record():
    return SimpleNamespace(id=1, unique_alert_id="CH-ALERT", payload_hash="a" * 64)


def review(**changes):
    return SimpleNamespace(
        status="resolved",
        basis_payload_hash="a" * 64,
        resolution={
            "origin": "business_rule",
            "hub_status_changed": False,
            "closing_note": "Retained original local note.",
            "rule_id": 7,
            "rule_version": 2,
            **changes,
        },
    )


def test_local_rule_closure_does_not_confirm_or_deny_hub_closure():
    value = summary(record(), review(), environment="prd")
    assert value["local_label"] == "Local processing completed"
    assert value["hub_label"] == "Not verified" and value["hub_closed"] is None
    assert value["closing_note"] == "Retained original local note."
    assert value["mapping_label"] == "Not reviewed — local note only"
    assert value["rule_id"] == 7 and value["rule_version"] == 2
    assert "No Hub closure request sent by this rule" in value["transmission_label"]


@pytest.mark.parametrize("status", ["Closed", "Open", "Escalated"])
def test_explicit_read_is_separate_and_does_not_mutate_local_decision(status):
    r = review()
    before = dict(r.resolution)
    at = datetime(2026, 12, 1, tzinfo=UTC)
    result = summary(
        record(),
        r,
        environment="prd",
        investigation=SimpleNamespace(state="available", alert_status=status),
        checked_at=at,
    )
    assert result["hub_label"] == status + " observed"
    assert (
        result["hub_closed"] == (status == "Closed") and result["hub_checked_at"] == at
    )
    assert r.resolution == before and r.status == "resolved"


def test_latest_lookup_failure_is_not_presented_as_old_confirmed_closure():
    result = summary(
        record(),
        review(
            origin="ams_hub",
            environment="prd",
            source_version="a" * 64,
            alert_ids=["CH-ALERT"],
            observation=1,
        ),
        environment="prd",
        investigation=SimpleNamespace(state="unavailable", alert_status=""),
    )
    assert result["hub_closed"] is None and result["hub_label"] == "Not verified"


def test_source_change_and_environment_mismatch_do_not_confirm_closure():
    r = review(
        origin="ams_hub",
        environment="uat",
        source_version="a" * 64,
        alert_ids=["CH-ALERT"],
        observation=1,
    )
    assert summary(record(), r, environment="prd")["hub_closed"] is None
    r.basis_payload_hash = "b" * 64
    value = summary(record(), r, environment="uat")
    assert value["local_label"] == "Needs review" and not value["local_completed"]
    assert value["hub_closed"] is None and value["closing_note"] == ""


def test_foreign_support_and_historic_hub_evidence_are_labelled_separately():
    assert (
        summary(record(), review(basis="foreign_support_complete"))["local_label"]
        == "Local processing completed"
    )
    r = review(
        origin="ams_hub",
        environment="prd",
        source_version="a" * 64,
        alert_ids=["CH-ALERT"],
        observation=1,
    )
    assert (
        summary(record(), r, environment="prd")["hub_label"]
        == "Closure previously confirmed"
    )
    r.resolution["alert_ids"] = ["WRONG"]
    assert summary(record(), r, environment="prd")["hub_closed"] is None


def test_background_evidence_must_match_identity_source_and_environment():
    observation = SimpleNamespace(
        exception_id=1,
        source_version="a" * 64,
        environment="prd",
        state="available",
        checked_at=datetime(2026, 12, 1, tzinfo=UTC),
        data={"alert_id": "CH-ALERT", "alert_status": "Closed"},
    )
    assert (
        summary(record(), review(), environment="prd", observation=observation)[
            "hub_closed"
        ]
        is True
    )
    observation.source_version = "b" * 64
    assert (
        summary(record(), review(), environment="prd", observation=observation)[
            "hub_closed"
        ]
        is None
    )
