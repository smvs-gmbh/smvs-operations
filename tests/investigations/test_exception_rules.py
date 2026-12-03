import json
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.alert_desk.test_workspace import create_workspace, fixture_database
from app.domain.exceptions import automatic_repeat, rule_engine
from app.domain.exceptions import rule_conditions as predicates
from app.domain.models import (
    ExceptionReview,
    ExceptionReviewEvent,
    ExceptionRule,
    ExceptionRuleRevision,
    NMVSException,
)
from app.portal.exception_rule_routes import router
from tests.investigations.test_automatic_repeat import record


def config(action="complete_a7_repeat", tree=None):
    return {
        "conditions": tree or predicates.a7_conditions(),
        "action": action,
        "require_audit": False,
    }


@pytest.fixture
def database(tmp_path):
    engine, factory = fixture_database(tmp_path / "generic-rules.db")
    app = create_workspace(factory)
    app.include_router(router)
    with factory.begin() as s:
        row = s.get(NMVSException, 1)
        example = record()
        for field in [
            "error_code",
            "source_market",
            "source_location_id",
            "last_update_location_id",
            "alert_at",
            "evidence",
        ]:
            setattr(row, field, getattr(example, field))
        row.is_intermarket = 0
        ns = row.source_namespace
    yield app, factory, ns
    engine.dispose()


def save(factory, ns, *, configuration=None, enabled=True, identifier=None, version=0):
    with factory.begin() as s:
        row = rule_engine.save(
            s,
            ns,
            identifier,
            version,
            name="Synthetic rule",
            config=configuration or config(),
            enabled=enabled,
            actor="Portal user 7",
            reason="Synthetic approval of exception rule",
        )
        return row.id


@pytest.mark.parametrize(
    "tree",
    [
        {
            "field": "sourceLocationID",
            "operator": "field_equals",
            "other_field": "packLastUpdateLocationID",
        },
        {"field": "pluIntervalMinutes", "operator": "at_most", "value": "10"},
        {"field": "productCode", "operator": "equals", "value": "07680000000000"},
        {
            "any": [
                {"field": "errorCode", "operator": "equals", "value": "A3"},
                {"field": "errorCode", "operator": "equals", "value": "A7"},
            ]
        },
    ],
)
def test_typed_field_comparison_interval_and_or(tree):
    assert predicates.evaluate(record(), predicates.validate(tree))[0]


@pytest.mark.parametrize("value", [None, "", "invalid", "2026-01-01T00:00:00"])
def test_unknown_values_never_satisfy_negative_comparisons(value):
    r = record()
    r.evidence["packLastUpdateTimestamp"] = value
    assert not predicates.evaluate(
        r,
        {
            "field": "packLastUpdateTimestamp",
            "operator": "less_than",
            "value": "2027-01-01T00:00:00Z",
        },
    )[0]
    r.evidence["sourceLocationID"] = None
    r.evidence["packLastUpdateLocationID"] = None
    assert not predicates.evaluate(
        r,
        {
            "field": "sourceLocationID",
            "operator": "field_equals",
            "other_field": "packLastUpdateLocationID",
        },
    )[0]
    assert not predicates.evaluate(
        r, {"field": "sourceLocationID", "operator": "not_equals", "value": "OTHER"}
    )[0]


def test_false_boolean_and_zero_are_known_values():
    r = record()
    r.evidence.update(manualEntry=False, numberOfDispenseAttempts=0)
    for field, value in [("manualEntry", False), ("numberOfDispenseAttempts", "0")]:
        assert predicates.evaluate(
            r,
            predicates.validate({"field": field, "operator": "equals", "value": value}),
        )[0]
    r.evidence["manualEntry"] = "False"
    assert not predicates.evaluate(
        r, {"field": "manualEntry", "operator": "equals", "value": False}
    )[0]


def test_expiry_and_offset_timestamps():
    r = record()
    r.evidence["providedExpiryDate"] = "280430"
    assert predicates.evaluate(
        r,
        predicates.validate(
            {"field": "providedExpiryDate", "operator": "equals", "value": "2028-04-30"}
        ),
    )[0]
    r.evidence["providedExpiryDate"] = "280400"
    assert not predicates.evaluate(
        r,
        {"field": "providedExpiryDate", "operator": "less_than", "value": "2029-01-01"},
    )[0]
    r.evidence["packLastUpdateTimestamp"] = (
        r.alert_at - timedelta(minutes=10) + timedelta(hours=1)
    ).isoformat() + "+01:00"
    assert predicates.evaluate(
        r, {"field": "pluIntervalMinutes", "operator": "equals", "value": "10"}
    )[0]


@pytest.mark.parametrize(
    "tree",
    [
        {"all": []},
        {"any": [], "all": []},
        {"field": "__dict__", "operator": "equals", "value": "x"},
        {"field": "errorCode", "operator": "exec", "value": "x"},
        {
            "field": "sourceMarket",
            "operator": "field_equals",
            "other_field": "alertDateTime",
        },
        {"field": "errorCode", "operator": "field_equals", "other_field": "errorCode"},
        {"field": "manualEntry", "operator": "equals", "value": "false"},
        {
            "field": "alertDateTime",
            "operator": "equals",
            "value": "2026-12-01T00:00:00",
        },
        {"field": "pluIntervalMinutes", "operator": "equals", "value": "NaN"},
        {"all": [{"field": "errorCode", "operator": "equals", "value": "A7"}] * 31},
        {
            "all": [
                {
                    "all": [
                        {
                            "all": [
                                {
                                    "all": [
                                        {
                                            "field": "errorCode",
                                            "operator": "equals",
                                            "value": "A7",
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                }
            ]
        },
    ],
)
def test_invalid_trees_rejected(tree):
    with pytest.raises((ValueError, TypeError)):
        predicates.validate(tree)


def test_revision_and_worker_progress_do_not_share_version(database):
    _, factory, ns = database
    identifier = save(factory, ns)
    assert rule_engine.tick(factory) == 1
    assert rule_engine.tick(factory) == 0
    assert rule_engine.tick(factory) == 0
    with factory() as s:
        row = s.get(ExceptionRule, identifier)
        assert row.version == 1 and row.actions == 1
        review = s.get(ExceptionReview, 1)
        assert review.status == "resolved" and review.resolution["rule_revision_id"]
        assert review.resolution["rule_configuration"] == config()
        assert s.scalar(select(func.count()).select_from(ExceptionReviewEvent)) == 1
    save(factory, ns, identifier=identifier, version=1, enabled=False)
    assert rule_engine.tick(factory) == 0
    with factory() as s:
        assert s.get(ExceptionRule, identifier).version == 2
        assert s.scalar(select(func.count()).select_from(ExceptionRuleRevision)) == 2
    with pytest.raises(automatic_repeat.PolicyChanged):
        save(factory, ns, identifier=identifier, version=1)


def test_draft_preview_matches_worker_and_is_read_only(database):
    _, factory, ns = database
    identifier = save(factory, ns, enabled=False)
    with factory() as s:
        result = rule_engine.preview(s, ns, config())
        assert result["eligible"] == 1 and result["matched"] == 1
        assert s.get(ExceptionReview, 1) is None
        assert s.get(ExceptionRule, identifier).evaluations == 0
    assert rule_engine.tick(factory) == 0


def test_arbitrary_filter_cannot_close_a3_but_can_mark_for_manual_review(database):
    _, factory, ns = database
    tree = {"field": "errorCode", "operator": "equals", "value": "A3"}
    with factory.begin() as s:
        row = s.get(NMVSException, 1)
        row.error_code = "A3"
    save(factory, ns, configuration=config(tree=tree))
    assert rule_engine.tick(factory) == 0
    save(factory, ns, configuration=config("mark_for_review", tree))
    assert rule_engine.tick(factory) == 2
    with factory() as s:
        review = s.get(ExceptionReview, 1)
        assert review.status == "to_do" and review.resolution is None
        assert (
            review.analysis["exception_rule"]["rule_configuration"]["action"]
            == "mark_for_review"
        )
    assert rule_engine.tick(factory) == 0


def test_prior_mark_protects_from_later_completion(database):
    _, factory, ns = database
    save(factory, ns, configuration=config("mark_for_review"))
    save(factory, ns)
    assert rule_engine.tick(factory) == 1
    with factory() as s:
        assert s.get(ExceptionReview, 1).status == "to_do"
        assert s.scalar(select(func.count()).select_from(ExceptionReviewEvent)) == 1


def test_profile_still_checks_state_operation_and_identity(database):
    _, factory, ns = database
    save(
        factory,
        ns,
        configuration=config(
            tree={"field": "errorCode", "operator": "equals", "value": "A7"}
        ),
    )
    with factory.begin() as s:
        r = s.get(NMVSException, 1)
        r.evidence = {
            **r.evidence,
            "currentPackState": "Supplied",
            "requestedPackTargetState": "Supplied",
        }
    assert rule_engine.tick(factory) == 0
    with factory() as s:
        assert (
            rule_engine.preview(
                s,
                ns,
                config(
                    tree={"field": "errorCode", "operator": "equals", "value": "A7"}
                ),
            )["eligible"]
            == 0
        )


def test_corrupt_or_unversioned_configuration_is_inert(database):
    _, factory, ns = database
    identifier = save(factory, ns)
    with factory.begin() as s:
        row = s.get(ExceptionRule, identifier)
        row.configuration = {**config(), "action": "arbitrary_code"}
    assert rule_engine.tick(factory) == 0
    with factory.begin() as s:
        s.get(ExceptionRule, identifier).configuration = config("mark_for_review")
    assert rule_engine.tick(factory) == 0


def test_routes_origin_admin_acknowledgement_namespace_and_preview(database):
    app, factory, _ns = database
    origin = "http://localhost:8021"
    headers = {"Origin": origin}
    data = {
        "name": "Synthetic browser rule",
        "version": "0",
        "conditions": json.dumps(predicates.a7_conditions()),
        "action": "complete_a7_repeat",
        "reason": "Approved synthetic configuration",
        "enabled": "yes",
    }
    with TestClient(app, base_url=origin, client=("127.0.0.1", 1234)) as client:
        assert client.get("/intelligence/exception-rules/new").status_code == 200
        assert (
            client.post("/intelligence/exception-rules/new/save", data=data).status_code
            == 403
        )
        preview = client.post(
            "/intelligence/exception-rules/new/preview", data=data, headers=headers
        )
        assert preview.status_code == 200 and "1 eligible" in preview.text
        with factory() as s:
            assert s.scalar(select(func.count()).select_from(ExceptionRule)) == 0
        assert (
            client.post(
                "/intelligence/exception-rules/new/save", data=data, headers=headers
            ).status_code
            == 422
        )
        result = client.post(
            "/intelligence/exception-rules/new/save",
            data={**data, "acknowledge": "yes"},
            headers=headers,
            follow_redirects=False,
        )
        assert result.status_code == 303
        path = result.headers["location"]
        assert client.get(path).status_code == 200
        assert (
            client.post(
                path.split("?")[0] + "/save", data=data, headers=headers
            ).status_code
            == 409
        )


def test_nonadmin_is_refused():
    from types import SimpleNamespace

    from fastapi import HTTPException

    from app.portal.exception_rule_routes import admin

    with pytest.raises(HTTPException) as error:
        admin(
            SimpleNamespace(
                state=SimpleNamespace(portal_user=SimpleNamespace(is_admin=False))
            )
        )
    assert error.value.status_code == 403


@pytest.mark.parametrize("action", ["complete_a7_repeat", "mark_for_review", "complete_local"])
@pytest.mark.parametrize("kind", ["request", "instruction"])
def test_generic_actions_preserve_active_investigations_in_preview_and_worker(
    database, action, kind
):
    from app.domain.investigations.pilot import now
    from app.domain.models import (
        AlertDeskCaseUpdate,
        AlertDeskResponseRequest,
        PortalUser,
    )

    _, factory, ns = database
    rule_config = config(action)
    if action == "complete_local":
        rule_config["closing_note"] = "Local processing completed; Hub unchanged."
    save(factory, ns, configuration=rule_config)
    with factory.begin() as s:
        r = s.get(NMVSException, 1)
        actor = s.scalar(select(PortalUser.id))
        if kind == "request":
            s.add(
                AlertDeskResponseRequest(
                    exception_id=1,
                    role="end_user",
                    crm_organisation_id=1,
                    source_version=r.payload_hash,
                    after_event_id=0,
                    actor_id=actor,
                    requested_at=now(),
                    due_on=now().date(),
                )
            )
        else:
            s.add(
                AlertDeskCaseUpdate(
                    exception_id=1,
                    source_version=r.payload_hash,
                    actor_id=actor,
                    created_at=now(),
                    pack_instruction="hold",
                    follow_up=True,
                    concluded=False,
                    note="Awaiting supporting evidence",
                    notification="none",
                )
            )
    with factory() as s:
        assert rule_engine.preview(s, ns, rule_config)["eligible"] == 0
    assert rule_engine.tick(factory) == 0


def test_numeric_organisation_identifier_remains_text():
    r = record()
    r.evidence["organisationID"] = 57
    assert predicates.evaluate(
        r,
        predicates.validate(
            {"field": "organisationID", "operator": "equals", "value": "57"}
        ),
    )[0]


def test_namespace_and_revision_identity_are_enforced(database):
    _, factory, ns = database
    identifier = save(factory, ns)
    assert rule_engine.run_one(factory, "different-source", identifier) == 0
    with pytest.raises(automatic_repeat.PolicyChanged):
        save(factory, "different-source", identifier=identifier, version=1)
    with factory.begin() as s:
        row = s.get(ExceptionRule, identifier)
        row.version = 9
    assert rule_engine.tick(factory) == 0


def test_migrated_legacy_policy_has_single_execution_owner(database):
    _, factory, ns = database
    from tests.investigations.test_automatic_repeat import policy

    with factory.begin() as s:
        automatic_repeat.configure(s, ns, 1, policy(enabled=True))
    identifier = save(factory, ns)
    with factory.begin() as s:
        s.get(ExceptionRule, identifier).legacy_key = automatic_repeat.RULE_ID
    assert automatic_repeat.tick(factory) == 0
    assert rule_engine.tick(factory) == 1


def test_closing_note_is_separate_versioned_and_not_retroactive(database):
    _, factory, ns = database
    note = "Same-location repeated export.\nNo additional action required."
    rule_config = {**config(), "closing_note": note}
    identifier = save(factory, ns, configuration=rule_config)
    with factory() as s:
        result = rule_engine.preview(s, ns, rule_config)
        assert result["eligible"] == 1 and s.get(ExceptionReview, 1) is None
    assert rule_engine.tick(factory) == 1
    with factory() as s:
        decision = s.get(ExceptionReview, 1).resolution
        assert decision["closing_note"] == note
        assert decision["reason"] != note
        assert decision["rule_configuration"]["closing_note"] == note
        event = s.scalar(
            select(ExceptionReviewEvent).where(ExceptionReviewEvent.exception_id == 1)
        )
        assert event.after["resolution"]["closing_note"] == note
        assert decision["hub_status_changed"] is False
    save(
        factory,
        ns,
        identifier=identifier,
        version=1,
        configuration={
            **config(),
            "closing_note": "Updated note for future decisions.",
        },
    )
    assert rule_engine.tick(factory) == 0
    with factory() as s:
        assert s.get(ExceptionReview, 1).resolution["closing_note"] == note
        assert (
            s.scalar(
                select(ExceptionRuleRevision).where(
                    ExceptionRuleRevision.rule_id == identifier,
                    ExceptionRuleRevision.version == 1,
                )
            ).configuration["closing_note"]
            == note
        )


@pytest.mark.parametrize("note", [None, 17, "x" * 1001])
def test_invalid_closing_notes_are_rejected(note):
    with pytest.raises(ValueError, match="closing note"):
        rule_engine.configuration({**config(), "closing_note": note})


def test_closing_note_cannot_be_used_for_marking():
    with pytest.raises(ValueError, match="completion only"):
        rule_engine.configuration(
            {**config("mark_for_review"), "closing_note": "Do not imply a closure."}
        )
    assert (
        rule_engine.configuration(config()) == config()
    )  # Old snapshots remain valid.


def test_note_preview_save_and_safe_rendering(database):
    app, factory, _ns = database
    origin = "http://localhost:8021"
    headers = {"Origin": origin}
    note = '<script>alert("unsafe")</script>\nLocal evidence checked.'
    data = {
        "name": "Note test",
        "version": "0",
        "conditions": json.dumps(predicates.a7_conditions()),
        "action": "complete_a7_repeat",
        "reason": "Approved note configuration",
        "closing_note": note,
    }
    with TestClient(app, base_url=origin, client=("127.0.0.1", 1234)) as client:
        result = client.post(
            "/intelligence/exception-rules/new/preview", data=data, headers=headers
        )
        assert result.status_code == 200 and "&lt;script&gt;" in result.text
        assert note not in result.text
        result = client.post(
            "/intelligence/exception-rules/new/save",
            data=data,
            headers=headers,
            follow_redirects=False,
        )
        assert result.status_code == 303
    with factory() as s:
        assert s.scalar(select(ExceptionRule)).configuration["closing_note"] == note
        assert s.get(ExceptionReview, 1) is None


def test_local_and_hub_labels_and_reason_mapping_are_display_only(database):
    app, factory, ns = database
    note = "Keep this exact note for later Hub review."
    save(factory, ns, configuration={**config(), "closing_note": note})
    assert rule_engine.tick(factory) == 1
    with factory() as s:
        before = s.scalar(select(func.count()).select_from(ExceptionReviewEvent))
        source = s.get(NMVSException, 1).payload_hash
    with TestClient(
        app, base_url="http://localhost:8021", client=("127.0.0.1", 1234)
    ) as client:
        for path in [
            "/exceptions/1",
            "/exceptions/1/analysis",
            "/exceptions/1/work-audit",
        ]:
            page = client.get(path)
            assert page.status_code == 200
            assert (
                "Local closing note" in page.text
                or "Retained local closing note" in page.text
            )
            assert "Not reviewed — local note only" in page.text
            assert note in page.text
        page = client.get("/exceptions/1").text
        assert "Local processing completed" in page and "Not verified" in page
        assert "No Hub closure request sent by this rule" in page
    with factory() as s:
        assert (
            s.scalar(select(func.count()).select_from(ExceptionReviewEvent)) == before
        )
        assert s.get(NMVSException, 1).payload_hash == source
        decision = s.get(ExceptionReview, 1).resolution
        assert (
            decision["closure_target"] == "local"
            and decision["hub_reason_mapping"] == "not_reviewed"
        )
