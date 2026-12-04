"""Configurable local A7 completion. Never calls NMVS/AMS or changes pack state."""

import re
from dataclasses import asdict, dataclass
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app.domain.exceptions import repeat_evidence
from app.domain.exceptions import review as reviews
from app.domain.investigations import rca
from app.domain.models import (
    AlertDeskAttachment,
    AlertDeskCaseUpdate,
    AlertDeskResponseRequest,
    ExceptionReview,
    ExceptionRule,
    IntelligenceRuleProgress,
    IntelligenceRuleRevision,
    NMVSException,
)

RULE_ID = "A7-repeat-operation"
EVALUATOR_VERSION = 3
BATCH_SIZE = 100


class PolicyChanged(ValueError):
    pass


@dataclass(frozen=True)
class Policy:
    enabled: bool = False
    operations: tuple[str, ...] = ("EXPORTED", "DESTROYED")
    markets: tuple[str, ...] = ()
    operation_codes: tuple[str, ...] = ()
    max_minutes: int | None = None
    actor: str = ""
    reason: str = ""


def policy_for(revision):
    raw = revision.automatic_config if revision else None
    if not isinstance(raw, dict) or not raw:
        return Policy()
    try:
        if "require_audit" in raw and type(raw["require_audit"]) is not bool:
            raise ValueError("Invalid historical configuration field.")
        policy = Policy(
            **{
                **{key: value for key, value in raw.items() if key != "require_audit"},
                "operations": tuple(raw["operations"]),
                "markets": tuple(raw["markets"]),
                "operation_codes": tuple(raw["operation_codes"]),
            }
        )
        validate(policy)
        return policy
    except (KeyError, TypeError, ValueError):
        return (
            Policy()
        )  # Unknown or corrupt configuration must never activate a worker.


def validate(policy):
    if type(policy.enabled) is not bool:
        raise ValueError("Choose a valid activation option.")
    if not policy.operations or not set(policy.operations) <= set(
        repeat_evidence.OPERATIONS
    ):
        raise ValueError("Choose Export, Destroy or both.")
    if any(not re.fullmatch(r"[A-Z]{2}", market) for market in policy.markets):
        raise ValueError("Use comma-separated two-letter market codes.")
    if any(not re.fullmatch(r"[0-9]{8}", code) for code in policy.operation_codes):
        raise ValueError("Use comma-separated eight-digit operation codes.")
    if policy.max_minutes is not None and (
        type(policy.max_minutes) is not int or not 1 <= policy.max_minutes <= 52_560_000
    ):
        raise ValueError(
            "Enter a positive maximum interval in minutes, up to 52,560,000, or leave it blank."
        )
    if (
        not isinstance(policy.actor, str)
        or not policy.actor
        or not isinstance(policy.reason, str)
        or not 10 <= len(policy.reason.strip()) <= 1000
    ):
        raise ValueError("Record a configuration reason of 10–1,000 characters.")


def latest(session, namespace, *, lock=False):
    query = (
        select(IntelligenceRuleRevision)
        .where(IntelligenceRuleRevision.source_namespace == namespace)
        .order_by(IntelligenceRuleRevision.version.desc())
        .limit(1)
    )
    return session.scalar(
        query.with_for_update().execution_options(populate_existing=True)
        if lock
        else query
    )


def configure(session, namespace, version, policy):
    validate(policy)
    # The same lock serialises configuration changes and worker decisions.
    progress = session.get(IntelligenceRuleProgress, namespace, with_for_update=True)
    if progress is None:
        progress = IntelligenceRuleProgress(
            source_namespace=namespace,
            rule_version=0,
            cursor_id=0,
            evaluations=0,
            completions=0,
        )
        session.add(progress)
        session.flush()
    current = latest(session, namespace, lock=True)
    if version != (current.version if current else 1):
        raise PolicyChanged("The rule changed. Reload the configuration.")
    revision = IntelligenceRuleRevision(
        source_namespace=namespace,
        version=version + 1,
        operation=current.operation if current else "",
        market=current.market if current else "",
        created_at=datetime.now(UTC).replace(tzinfo=None),
        automatic_config=asdict(policy),
    )
    session.add(revision)
    progress.rule_version, progress.cursor_id = version + 1, 0
    progress.evaluations = progress.completions = 0
    progress.last_tick_at = None
    return revision


def evaluate(record, policy):
    """Original event/PLU facts; a code never substitutes for missing evidence."""
    evidence = record.evidence or {}
    operation = evidence.get("attemptedOperation")
    if record.error_code != "A7" or operation not in policy.operations:
        return None, "Outside the configured A7 operations."
    if not all((record.product_code_scheme, record.product_code, record.serial_number)):
        return None, "Pack identity is incomplete."
    if policy.markets and record.source_market not in policy.markets:
        return None, "Outside the configured markets."
    code = evidence.get("operationCode")
    if code not in (None, "") and (
        not isinstance(code, str) or not re.fullmatch(r"[0-9]{8}", code)
    ):
        return None, "The operation code is malformed."
    if (
        policy.operation_codes
        and evidence.get("operationCode") not in policy.operation_codes
    ):
        return None, "Operation code is missing or outside the configured codes."
    for field, retained in [
        ("sourceMarket", record.source_market),
        ("sourceLocationID", record.source_location_id),
        ("packLastUpdateLocationID", record.last_update_location_id),
        ("productCode", record.product_code),
        ("serialNumber", record.serial_number),
        ("errorCode", record.error_code),
        ("productCodeScheme", record.product_code_scheme),
    ]:
        if field in evidence and evidence[field] != retained:
            return None, "Original and retained identifiers are inconsistent."
    if (
        not record.source_location_id
        or evidence.get("packLastUpdateLocationID", record.last_update_location_id)
        != record.source_location_id
    ):
        return None, "The same Location is not established."
    if (
        not record.source_market
        or evidence.get("packLastUpdateMarket") != record.source_market
    ):
        return None, "The same market is not established."
    target = repeat_evidence.OPERATIONS[operation][1]
    if any(
        not isinstance(evidence.get(field), str)
        or evidence[field].casefold() != target.casefold()
        for field in ("currentPackState", "requestedPackTargetState")
    ):
        return (
            None,
            "Current and requested states do not establish the repeated operation.",
        )
    try:
        plu = datetime.fromisoformat(
            evidence["packLastUpdateTimestamp"].replace("Z", "+00:00")
        )
        if plu.tzinfo is None or record.alert_at is None:
            raise ValueError()
        alert = (
            record.alert_at.replace(tzinfo=UTC)
            if record.alert_at.tzinfo is None
            else record.alert_at.astimezone(UTC)
        )
        if "alertDateTime" in evidence:
            original_alert = datetime.fromisoformat(
                evidence["alertDateTime"].replace("Z", "+00:00")
            )
            if original_alert.tzinfo is None or original_alert.astimezone(UTC) != alert:
                raise ValueError()
        elapsed = (alert - plu.astimezone(UTC)).total_seconds()
        if (
            elapsed <= 0
            or policy.max_minutes is not None
            and elapsed > policy.max_minutes * 60
        ):
            raise ValueError()
    except (KeyError, AttributeError, TypeError, ValueError, OverflowError):
        return (
            None,
            "PLU timing is missing, ambiguous or outside the configured interval.",
        )
    return (
        {
            "error_code": record.error_code,
            "product_code_scheme": record.product_code_scheme,
            "product_code": record.product_code,
            "serial_number": record.serial_number,
            "operation": operation,
            "operation_code": evidence.get("operationCode"),
            "source_market": record.source_market,
            "source_location_id": record.source_location_id,
            "plu_location_id": evidence.get(
                "packLastUpdateLocationID", record.last_update_location_id
            ),
            "plu_market": evidence["packLastUpdateMarket"],
            "plu_timestamp": evidence["packLastUpdateTimestamp"],
            "alert_at": alert.isoformat(),
            "current_state": evidence["currentPackState"],
            "requested_state": evidence["requestedPackTargetState"],
            "source_version": record.payload_hash,
        },
        "The original alert establishes a repeated state-change request at the same Location.",
    )


def protected_review(review):
    return bool(
        review
        and (
            review.status in {"resolved", "to_do"}
            or any(
                (
                    review.cause,
                    review.findings,
                    review.analysis,
                    review.review_reason,
                    review.next_action,
                    review.due_date,
                )
            )
        )
    )


def assess(
    session, record, review, policy, findings=None, *, lock=False, collaboration=None
):
    proof, reason = evaluate(record, policy)
    if not proof:
        return None, reason
    if protected_review(review):
        return (
            None,
            "An existing decision or individual investigation requires manual review.",
        )
    if collaboration is not None:
        if record.id in collaboration:
            return None, collaboration[record.id]
    else:
        if findings is None:
            findings = rca.participant_findings(session, [record.id], lock=lock)
        if findings.get(record.id):
            return None, "Participant findings require manual review."
        for model in (AlertDeskResponseRequest, AlertDeskCaseUpdate):
            query = (
                select(model.id)
                .where(
                    model.exception_id == record.id,
                    model.source_version == record.payload_hash,
                )
                .limit(1)
            )
            if session.scalar(query.with_for_update() if lock else query):
                return (
                    None,
                    "An SMVS response request or case instruction requires manual review.",
                )
        attachment_query = (
            select(AlertDeskAttachment.id)
            .where(
                AlertDeskAttachment.exception_id == record.id,
                AlertDeskAttachment.source_version == record.payload_hash,
            )
            .limit(1)
        )
        attachment = session.scalar(
            attachment_query.with_for_update() if lock else attachment_query
        )
        if attachment:
            return None, "Shared evidence requires manual review."
    scope = rca.responsibility(session, record)
    if scope == "unconfirmed":
        return None, "Market responsibility is unconfirmed."
    proof["responsibility"] = scope
    return proof, reason


def tick(sessions):
    from app.portal.exception_queries import namespace

    try:
        with sessions() as session, session.begin():
            ns = namespace(session)
            if session.scalar(
                select(ExceptionRule.id).where(
                    ExceptionRule.source_namespace == ns,
                    ExceptionRule.legacy_key == RULE_ID,
                )
            ):
                return 0  # This policy is now owned by the generic rule engine.
            revision = latest(session, ns)
            policy = policy_for(revision)
            if not policy.enabled:
                return 0
            progress = session.get(
                IntelligenceRuleProgress,
                ns,
                with_for_update=True,
                populate_existing=True,
            )
            if progress is None:
                return 0  # Activation must have persisted its progress/locking row.
            revision = latest(session, ns, lock=True)
            policy = policy_for(revision)
            if not policy.enabled:
                return 0
            if progress.rule_version != revision.version:
                progress.rule_version, progress.cursor_id = revision.version, 0
                progress.evaluations = progress.completions = 0
            records = session.scalars(
                select(NMVSException)
                .where(
                    NMVSException.source_namespace == ns,
                    NMVSException.error_code == "A7",
                    NMVSException.id > progress.cursor_id,
                    NMVSException.evidence["attemptedOperation"]
                    .as_string()
                    .in_(policy.operations),
                )
                .order_by(NMVSException.id)
                .limit(BATCH_SIZE)
                .with_for_update()
            ).all()
            progress.last_tick_at = datetime.now(UTC).replace(tzinfo=None)
            if not records:
                progress.cursor_id = 0
                return 0
            findings = rca.participant_findings(
                session, [record.id for record in records], lock=True
            )
            completed = 0
            for record in records:
                review = session.get(
                    ExceptionReview,
                    record.id,
                    with_for_update=True,
                    populate_existing=True,
                )
                proof, reason = assess(
                    session, record, review, policy, findings, lock=True
                )
                progress.cursor_id = record.id
                progress.evaluations += 1
                if not proof:
                    continue
                foreign = proof["responsibility"] == "foreign"
                decision = {
                    "basis": "foreign_support_complete"
                    if foreign
                    else "observed_repeat_export"
                    if proof["operation"] == "EXPORTED"
                    else "observed_repeat_destroy",
                    "origin": "business_rule",
                    "automatic": True,
                    "rule_id": RULE_ID,
                    "rule_version": revision.version,
                    "rule_revision_id": revision.id,
                    "evaluator_version": EVALUATOR_VERSION,
                    "rule_configuration": asdict(policy),
                    "evidence": proof,
                    "responsibility": proof["responsibility"],
                    "reason": reason,
                    "resolved_at": progress.last_tick_at.isoformat() + "Z",
                    "hub_status_changed": False,
                    "pack_state_changed": False,
                }
                if "require_audit" in revision.automatic_config:
                    decision["stored_rule_configuration"] = revision.automatic_config
                    decision["retired_configuration_fields"] = ["require_audit"]
                values = {
                    "status": "resolved",
                    "cause": "Repeated operation on the same pack",
                    "findings": reason,
                    "next_action": "",
                    "due_date": None,
                    "review_reason": policy.reason,
                    "analysis": None,
                    "resolution": decision,
                }
                reviews.save(
                    session,
                    record,
                    review.version if review else 0,
                    record.payload_hash,
                    values,
                    record.id,
                    actor=f"Business rule {RULE_ID} v{revision.version}; enabled by {policy.actor}",
                )
                completed += 1
            progress.completions += completed
            return completed
    except (IntegrityError, StaleDataError):
        return 0
