from datetime import timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import func, select

from app.alert_desk.test_workspace import create_workspace, fixture_database
from app.domain.exceptions import automatic_repeat as rule
from app.domain.investigations import pilot
from app.domain.models import (
    ExceptionReview,
    ExceptionReviewEvent,
    IntelligenceRuleProgress,
    IntelligenceRuleRevision,
    NMVSException,
)


def record(operation="EXPORTED"):
    target = {"EXPORTED": "Exported", "DESTROYED": "Destroyed"}[operation]
    now = pilot.now()
    return SimpleNamespace(
        id=1,
        error_code="A7",
        product_code_scheme="GTIN",
        product_code="07680000000000",
        serial_number="PACK-1",
        source_market="CH",
        source_location_id="LOCATION",
        last_update_location_id="LOCATION",
        alert_at=now,
        payload_hash="a" * 64,
        evidence={
            "attemptedOperation": operation,
            "currentPackState": target,
            "requestedPackTargetState": target,
            "packLastUpdateMarket": "CH",
            "packLastUpdateLocationID": "LOCATION",
            "packLastUpdateTimestamp": (now - timedelta(minutes=10)).isoformat() + "Z",
        },
    )


def policy(**kwargs):
    return rule.Policy(
        actor="Portal user 7", reason="Approved same-location repeat policy", **kwargs
    )


@pytest.fixture
def database(tmp_path):
    engine, factory = fixture_database(tmp_path / "rules.db")
    create_workspace(factory)
    with factory.begin() as session:
        row = session.get(NMVSException, 1)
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
        namespace = row.source_namespace
    yield factory, namespace
    engine.dispose()


def enable(factory, namespace, **kwargs):
    with factory.begin() as session:
        rule.configure(session, namespace, 1, policy(enabled=True, **kwargs))


@pytest.mark.parametrize("operation", ["EXPORTED", "DESTROYED"])
def test_original_event_can_match_without_an_audit_or_operation_code(operation):
    proof, _ = rule.evaluate(record(operation), policy())
    assert (
        proof
        and proof["operation"] == operation
        and proof["source_version"] == "a" * 64
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("currentPackState", "Active"),
        ("currentPackState", None),
        ("requestedPackTargetState", "Supplied"),
        ("packLastUpdateMarket", "DE"),
        ("packLastUpdateMarket", None),
        ("packLastUpdateLocationID", "OTHER"),
        ("packLastUpdateLocationID", None),
        ("packLastUpdateTimestamp", None),
        ("packLastUpdateTimestamp", "2026-01-01T12:00:00"),
        ("packLastUpdateTimestamp", "invalid"),
        ("sourceMarket", "DE"),
        ("sourceLocationID", "OTHER"),
        ("productCode", "different"),
        ("serialNumber", "PACK-2"),
        ("errorCode", "A24"),
        ("productCodeScheme", "PPN"),
    ],
)
def test_missing_or_conflicting_facts_fail_closed(field, value):
    row = record()
    row.evidence[field] = value
    assert rule.evaluate(row, policy())[0] is None


def test_codes_markets_time_and_operations_are_independent_constraints():
    row = record()
    assert not rule.evaluate(row, policy(operation_codes=("51320401",)))[0]
    row.evidence["operationCode"] = "51320401"
    assert rule.evaluate(row, policy(operation_codes=("51320401",)))[0]
    assert not rule.evaluate(row, policy(markets=("DE",)))[0]
    assert not rule.evaluate(row, policy(operations=("DESTROYED",)))[0]
    assert not rule.evaluate(row, policy(max_minutes=9))[0]
    assert rule.evaluate(row, policy(max_minutes=10))[0]
    row.evidence["packLastUpdateTimestamp"] = row.alert_at.isoformat() + "Z"
    assert not rule.evaluate(row, policy())[0]
    row.evidence["packLastUpdateTimestamp"] = (
        row.alert_at + timedelta(seconds=1)
    ).isoformat() + "Z"
    assert not rule.evaluate(row, policy())[0]
    row.evidence["packLastUpdateTimestamp"] = (
        row.alert_at - timedelta(minutes=10) + timedelta(hours=1)
    ).isoformat() + "+01:00"
    assert rule.evaluate(row, policy(max_minutes=10))[0]


def test_default_disabled_and_corrupt_configuration_never_runs(database):
    factory, ns = database
    assert rule.tick(factory) == 0
    enable(factory, ns)
    with factory.begin() as session:
        revision = rule.latest(session, ns)
        revision.automatic_config = {"enabled": "true"}
    assert rule.tick(factory) == 0
    with factory() as session:
        assert session.get(ExceptionReview, 1) is None


def test_worker_records_exact_evidence_and_is_idempotent(database):
    factory, ns = database
    enable(factory, ns)
    assert rule.tick(factory) == 1
    for _ in range(3):
        assert rule.tick(factory) == 0
    with factory() as session:
        review = session.get(ExceptionReview, 1)
        decision = review.resolution
        assert review.status == "resolved" and decision["automatic"]
        assert (
            decision["rule_version"] == 2
            and decision["rule_configuration"]["actor"] == "Portal user 7"
        )
        assert (
            decision["evidence"]["serial_number"]
            == session.get(NMVSException, 1).serial_number
        )
        assert not decision["hub_status_changed"] and not decision["pack_state_changed"]
        assert decision["basis"] == "observed_repeat_export"
        events = session.scalars(
            select(ExceptionReviewEvent).where(ExceptionReviewEvent.exception_id == 1)
        ).all()
        assert len(events) == 1 and "Portal user 7" in events[0].actor
        assert session.get(IntelligenceRuleProgress, ns).completions == 1
        assert session.get(NMVSException, 1).evidence["currentPackState"] == "Exported"


def test_disable_stale_policy_and_existing_revision_are_retained(database):
    factory, ns = database
    enable(factory, ns)
    with factory.begin() as session, pytest.raises(rule.PolicyChanged):
        rule.configure(session, ns, 1, policy(enabled=False))
    with factory.begin() as session:
        rule.configure(session, ns, 2, policy(enabled=False))
    assert rule.tick(factory) == 0
    with factory() as session:
        assert (
            session.scalar(select(func.count()).select_from(IntelligenceRuleRevision))
            == 2
        )
        assert rule.latest(session, ns).automatic_config["enabled"] is False


@pytest.mark.parametrize(
    "field,value",
    [
        ("status", "to_do"),
        ("status", "resolved"),
        ("findings", "Possible falsification"),
        ("next_action", "Contact MAH"),
        ("cause", "Unknown"),
        ("review_reason", "Reopened by SMVS"),
        ("analysis", {"assessment": "suspected"}),
        ("due_date", pilot.now().date()),
    ],
)
def test_individual_work_is_never_overwritten(database, field, value):
    factory, ns = database
    enable(factory, ns)
    with factory.begin() as session:
        row = session.get(NMVSException, 1)
        review = ExceptionReview(
            exception_id=1,
            status="open",
            cause="",
            findings="",
            next_action="",
            review_reason="",
            basis_payload_hash=row.payload_hash,
            updated_at=pilot.now(),
        )
        setattr(review, field, value)
        session.add(review)
    assert rule.tick(factory) == 0
    with factory() as session:
        assert getattr(session.get(ExceptionReview, 1), field) == value


def test_audit_requirement_and_participant_feedback_are_respected(
    database, monkeypatch
):
    factory, ns = database
    enable(factory, ns, require_audit=True)
    assert rule.tick(factory) == 0
    with factory.begin() as session:
        rule.configure(session, ns, 2, policy(enabled=True))
    monkeypatch.setattr(
        rule.rca,
        "participant_findings",
        lambda session, ids, **kwargs: {1: {"mah": object()}},
    )
    assert rule.tick(factory) == 0


def test_foreign_market_completes_support_and_other_alerts_stay_manual(database):
    factory, ns = database
    enable(factory, ns)
    with factory.begin() as session:
        row = session.get(NMVSException, 1)
        row.source_market = "DE"
        row.evidence = {**row.evidence, "packLastUpdateMarket": "DE"}
    assert rule.tick(factory) == 1
    with factory() as session:
        assert (
            session.get(ExceptionReview, 1).resolution["basis"]
            == "foreign_support_complete"
        )
        assert session.get(ExceptionReview, 3) is None


def test_worker_is_bounded_and_processes_existing_and_new_alerts(database, monkeypatch):
    factory, ns = database
    enable(factory, ns)
    monkeypatch.setattr(rule, "BATCH_SIZE", 1)
    with factory.begin() as session:
        row = session.get(NMVSException, 2)
        example = record("DESTROYED")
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
    assert rule.tick(factory) == 1
    with factory() as session:
        assert session.get(ExceptionReview, 2) is None
    assert rule.tick(factory) == 1
    with factory() as session:
        assert (
            session.get(ExceptionReview, 2).resolution["evidence"]["operation"]
            == "DESTROYED"
        )


def test_configuration_route_requires_admin_origin_acknowledgement_and_current_version(
    database,
):
    from fastapi.testclient import TestClient

    from app.portal.intelligence_routes import router

    factory, ns = database
    app = create_workspace(factory)
    app.include_router(router)
    origin = "http://localhost:8021"
    headers = {"Origin": origin}
    data = {
        "version": "1",
        "operations": "EXPORTED,DESTROYED",
        "markets": "CH,DE",
        "operation_codes": "",
        "max_minutes": "",
        "reason": "Approved local completion policy",
        "enabled": "yes",
    }
    with TestClient(app, base_url=origin, client=("127.0.0.1", 1234)) as client:
        assert (
            client.post("/intelligence/rules/automatic", data=data).status_code == 403
        )
        assert (
            client.post(
                "/intelligence/rules/automatic", data=data, headers=headers
            ).status_code
            == 422
        )
        with factory() as session:
            assert rule.latest(session, ns) is None
        assert (
            client.post(
                "/intelligence/rules/automatic",
                data={**data, "acknowledge": "yes"},
                headers=headers,
                follow_redirects=False,
            ).status_code
            == 303
        )
        assert (
            client.post(
                "/intelligence/rules/automatic",
                data={**data, "acknowledge": "yes"},
                headers=headers,
            ).status_code
            == 409
        )
        page = client.get("/intelligence/rules").text
        assert "Automatic local completion" in page and "Configuration reason" in page
        assert "Enable automatic local completion" in page
        assert (
            client.post(
                "/intelligence/rules/automatic",
                data={
                    **data,
                    "version": "2",
                    "acknowledge": "yes",
                    "operation_codes": "BAD",
                },
                headers=headers,
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/intelligence/rules/automatic",
                data={**data, "version": "2", "enabled": ""},
                headers=headers,
                follow_redirects=False,
            ).status_code
            == 303
        )
    assert rule.tick(factory) == 0


def test_reading_rules_and_preview_never_completes_a_case(database):
    from fastapi.testclient import TestClient

    from app.portal.intelligence_routes import router

    factory, ns = database
    app = create_workspace(factory)
    app.include_router(router)
    with factory() as s:
        day = s.get(NMVSException, 1).alert_at.date().isoformat()
    with TestClient(
        app, base_url="http://localhost:8021", client=("127.0.0.1", 1234)
    ) as client:
        response = client.get(
            "/intelligence/rules",
            params={
                "preview": "true",
                "evaluation": "automatic",
                "start": day,
                "end": day,
            },
        )
        assert response.status_code == 200 and "Matches" in response.text
    with factory() as s:
        assert s.get(ExceptionReview, 1) is None
        assert rule.latest(s, ns) is None


def test_source_revision_and_namespace_are_not_silently_rewritten(database):
    factory, ns = database
    enable(factory, ns)
    assert rule.tick(factory) == 1
    with factory.begin() as s:
        row = s.get(NMVSException, 1)
        row.payload_hash = "b" * 64
        original = s.get(ExceptionReview, 1).resolution
        other = s.get(NMVSException, 2)
        other.source_namespace = "another-source"
    for _ in range(3):
        assert rule.tick(factory) == 0
    with factory() as s:
        assert s.get(ExceptionReview, 1).resolution == original
        assert s.get(ExceptionReview, 1).basis_payload_hash != "b" * 64
        assert s.get(ExceptionReview, 2) is None


def test_attachments_and_uncertain_responsibility_require_manual_review(database):
    from uuid import uuid4

    from app.domain.models import AlertDeskAttachment

    factory, ns = database
    enable(factory, ns)
    with factory.begin() as s:
        row = s.get(NMVSException, 1)
        s.add(
            AlertDeskAttachment(
                exception_id=1,
                source_version=row.payload_hash,
                access_id=1,
                contact_version=1,
                role="mah",
                crm_organisation_id=1,
                submission_key=str(uuid4()),
                filename="evidence.txt",
                content_type="text/plain",
                byte_count=1,
                sha256="a" * 64,
                created_at=pilot.now(),
                content=b"x",
            )
        )
    assert rule.tick(factory) == 0
    with factory.begin() as s:
        s.query(AlertDeskAttachment).delete()
        s.get(NMVSException, 1).is_intermarket = None
    for _ in range(2):
        assert rule.tick(factory) == 0


def test_conflicting_original_alert_time_and_malformed_code_are_excluded():
    row = record()
    row.evidence["alertDateTime"] = (
        row.alert_at - timedelta(seconds=1)
    ).isoformat() + "Z"
    assert rule.evaluate(row, policy())[0] is None
    row.evidence["alertDateTime"] = row.alert_at.isoformat() + "Z"
    assert rule.evaluate(row, policy())[0]
    for code in [42, {}, "bad-code"]:
        row.evidence["operationCode"] = code
        assert rule.evaluate(row, policy())[0] is None


def test_test_rule_launcher_receives_database_configuration_only(tmp_path):
    import json
    import os
    import subprocess
    import sys
    from pathlib import Path

    root = tmp_path / "root"
    release = root / "releases" / "committed"
    module = release / "app" / "integration"
    module.mkdir(parents=True)
    (release / "app" / "__init__.py").write_text("")
    (module / "__init__.py").write_text("")
    (module / "local_rule_worker.py").write_text(
        "import json,os\ndef main(): print(json.dumps(sorted(os.environ)))\n"
    )
    (root / "current").symlink_to(release, target_is_directory=True)
    (root / "private").mkdir()
    config = root / "private" / "runtime.json"
    config.write_text(
        json.dumps(
            {
                "ENVIRONMENT": "test",
                "DB_NAME": "smvs_operations",
                "DB_USER": "fixture",
                "DB_PASSWORD": "synthetic",
                "SENDGRID_API_KEY": "synthetic-mail",
                "AMS_UAT_CLIENT_SECRET": "synthetic-hub",
                "ALERT_DESK_PILOT_SECRET": "synthetic-participant",
                "NMVS_SECRET": "synthetic-source",
            }
        )
    )
    config.chmod(0o600)
    result = subprocess.run(
        [
            sys.executable,
            str(Path("deploy/alert-desk-test/run_service.py").resolve()),
            "rules",
        ],
        env={
            **os.environ,
            "SMVS_TEST_ROOT": str(root),
            "CONNECT_SECRET": "ambient-synthetic",
        },
        capture_output=True,
        text=True,
        check=True,
        cwd=tmp_path,
    )
    keys = set(json.loads(result.stdout))
    assert {"ENVIRONMENT", "DB_NAME", "DB_USER", "DB_PASSWORD"} <= keys
    assert keys <= {
        "ENVIRONMENT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
        "PATH",
        "HOME",
        "LANG",
        "TZ",
        "LC_CTYPE",
    }


@pytest.mark.parametrize("kind", ["request", "instruction"])
def test_smvs_requested_investigation_or_pack_instruction_is_not_overridden(
    database, kind
):
    from app.domain.models import (
        AlertDeskCaseUpdate,
        AlertDeskResponseRequest,
        PortalUser,
    )

    factory, ns = database
    enable(factory, ns)
    with factory.begin() as s:
        source = s.get(NMVSException, 1)
        actor = s.scalar(select(PortalUser.id))
        if kind == "request":
            s.add(
                AlertDeskResponseRequest(
                    exception_id=1,
                    role="end_user",
                    crm_organisation_id=1,
                    source_version=source.payload_hash,
                    after_event_id=0,
                    actor_id=actor,
                    requested_at=pilot.now(),
                    due_on=pilot.now().date(),
                )
            )
        else:
            s.add(
                AlertDeskCaseUpdate(
                    exception_id=1,
                    source_version=source.payload_hash,
                    actor_id=actor,
                    created_at=pilot.now(),
                    pack_instruction="hold",
                    follow_up=True,
                    concluded=False,
                    note="Awaiting supporting evidence",
                    notification="none",
                )
            )
    assert rule.tick(factory) == 0
    with factory() as s:
        assert s.get(ExceptionReview, 1) is None
