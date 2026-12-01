"""Versioned exception rules with constrained actions and transactional local audit."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app.domain.exceptions import automatic_repeat as repeat
from app.domain.exceptions import review as reviews
from app.domain.exceptions import rule_conditions as conditions
from app.domain.models import (
    ExceptionReview,
    ExceptionRule,
    ExceptionRuleRevision,
    NMVSException,
)

EVALUATOR_VERSION = 3
BATCH_SIZE = 100
MAX_RULES = 25


def configuration(value):
    if (
        not isinstance(value, dict)
        or not {
            "conditions",
            "action",
            "require_audit",
        }
        <= set(value)
        or set(value) - {"conditions", "action", "require_audit", "closing_note"}
    ):
        raise ValueError("Provide conditions, an action and the audit requirement.")
    if value["action"] not in {"mark_for_review", "complete_a7_repeat"}:
        raise ValueError("Choose a supported local action.")
    if type(value["require_audit"]) is not bool:
        raise ValueError("Choose a valid audit requirement.")
    if value["action"] == "mark_for_review" and value["require_audit"]:
        raise ValueError("Additional Pack Audit Trail applies to A7 completion only.")
    note = value.get("closing_note", "")
    if not isinstance(note, str) or len(note) > 1000:
        raise ValueError("Use a local closing note of up to 1,000 characters.")
    if value["action"] != "complete_a7_repeat" and note.strip():
        raise ValueError("A closing note applies to local completion only.")
    # Old three-key snapshots retain their exact shape for revision equality.
    return {**value, "conditions": conditions.validate(value["conditions"])}


def save(
    session, namespace, identifier, version, *, name, config, enabled, actor, reason
):
    if not namespace or not isinstance(name, str) or not 1 <= len(name.strip()) <= 150:
        raise ValueError("Provide a rule name and a published source namespace.")
    if (
        type(enabled) is not bool
        or not actor
        or len(actor) > 100
        or not 10 <= len(reason.strip()) <= 1000
    ):
        raise ValueError("Record the author and a reason of 10–1,000 characters.")
    config = configuration(config)
    if identifier:
        row = session.scalar(
            select(ExceptionRule)
            .where(
                ExceptionRule.id == identifier,
                ExceptionRule.source_namespace == namespace,
            )
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        if not row or row.version != version:
            raise repeat.PolicyChanged("The rule changed. Reload before saving.")
    else:
        if version != 0:
            raise repeat.PolicyChanged("The rule changed. Reload before saving.")
        # Namespace state is shared with legacy configuration and serialises rule creation.
        from app.domain.models import IntelligenceRuleProgress

        progress = session.get(
            IntelligenceRuleProgress, namespace, with_for_update=True
        )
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
        rows = session.scalars(
            select(ExceptionRule.id)
            .where(ExceptionRule.source_namespace == namespace)
            .with_for_update()
        ).all()
        if len(rows) >= MAX_RULES:
            raise ValueError("Use up to 25 rules per source namespace.")
        row = ExceptionRule(
            source_namespace=namespace,
            legacy_key=None,
            cursor_id=0,
            evaluations=0,
            actions=0,
        )
        session.add(row)
    row.name, row.enabled, row.configuration = name.strip(), enabled, config
    # Rule version changes only with configuration, never as a worker heartbeat.
    row.version = version + 1
    row.cursor_id = row.evaluations = row.actions = 0
    row.last_tick_at = None
    session.flush()
    session.add(
        ExceptionRuleRevision(
            rule_id=row.id,
            version=row.version,
            name=row.name,
            enabled=enabled,
            configuration=config,
            actor=actor,
            reason=reason.strip(),
            created_at=datetime.now(UTC).replace(tzinfo=None),
        )
    )
    session.flush()
    return row


def assess(
    session, record, review, config, *, findings=None, lock=False, collaboration=None
):
    matched, explanation = conditions.evaluate(record, config["conditions"])
    if not matched:
        return False, explanation, None, "Conditions do not match."
    # Common protection applies to both marking and closing. Marking must not replace work.
    if config["action"] == "complete_a7_repeat":
        policy = repeat.Policy(require_audit=config["require_audit"])
        proof, reason = repeat.assess(
            session,
            record,
            review,
            policy,
            findings,
            lock=lock,
            collaboration=collaboration,
        )
        return bool(proof), explanation, proof, reason
    if repeat.protected_review(review):
        return (
            False,
            explanation,
            None,
            "An existing decision or investigation requires manual review.",
        )
    # Reuse collaboration guards without imposing A7-specific facts on marking rules.
    from app.domain.investigations import rca
    from app.domain.models import (
        AlertDeskAttachment,
        AlertDeskCaseUpdate,
        AlertDeskResponseRequest,
    )

    if collaboration is not None:
        reason = collaboration.get(record.id)
        return (
            (False, explanation, None, reason)
            if reason
            else (
                True,
                explanation,
                {"source_version": record.payload_hash},
                "Marked for manual review by exception rule.",
            )
        )
    if findings is None:
        findings = rca.participant_findings(session, [record.id], lock=lock)
    if findings.get(record.id):
        return False, explanation, None, "Participant findings require manual review."
    for model in (AlertDeskAttachment, AlertDeskCaseUpdate, AlertDeskResponseRequest):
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
                False,
                explanation,
                None,
                "Shared evidence or an SMVS request/instruction requires manual review.",
            )
    return (
        True,
        explanation,
        {"source_version": record.payload_hash},
        "Marked for manual review by exception rule.",
    )


def preview(session, namespace, config):
    config = configuration(config)
    # Stream the full scoped set; never compute a total from a display page.
    cursor, total, matched, eligible, samples = 0, 0, 0, 0, []
    while True:
        rows = session.execute(
            select(NMVSException, ExceptionReview)
            .outerjoin(
                ExceptionReview, ExceptionReview.exception_id == NMVSException.id
            )
            .where(
                NMVSException.source_namespace == namespace, NMVSException.id > cursor
            )
            .order_by(NMVSException.id)
            .limit(250)
        ).all()
        if not rows:
            break
        ids = [record.id for record, _ in rows]
        findings = repeat.rca.participant_findings(session, ids)
        collaboration = {
            identifier: "Participant findings require manual review."
            for identifier in findings
        }
        from app.domain.models import (
            AlertDeskAttachment,
            AlertDeskCaseUpdate,
            AlertDeskResponseRequest,
        )

        for model in (
            AlertDeskAttachment,
            AlertDeskCaseUpdate,
            AlertDeskResponseRequest,
        ):
            blocked = session.scalars(
                select(model.exception_id)
                .join(NMVSException, model.exception_id == NMVSException.id)
                .where(
                    model.exception_id.in_(ids),
                    model.source_version == NMVSException.payload_hash,
                )
            )
            collaboration.update(
                {
                    identifier: "Shared evidence or an SMVS request/instruction requires manual review."
                    for identifier in blocked
                }
            )
        for record, review in rows:
            cursor = record.id
            total += 1
            condition_match, _ = conditions.evaluate(record, config["conditions"])
            matched += int(condition_match)
            ok, trace, _proof, reason = assess(
                session, record, review, config, collaboration=collaboration
            )
            eligible += int(ok)
            if len(samples) < 25 and condition_match:
                samples.append(
                    {"record": record, "eligible": ok, "trace": trace, "reason": reason}
                )
    return {
        "total": total,
        "matched": matched,
        "eligible": eligible,
        "samples": samples,
    }


def run_one(sessions, namespace, identifier):
    try:
        with sessions() as session, session.begin():
            row = session.scalar(
                select(ExceptionRule)
                .where(
                    ExceptionRule.id == identifier,
                    ExceptionRule.source_namespace == namespace,
                )
                .with_for_update()
                .execution_options(populate_existing=True)
            )
            if not row or not row.enabled:
                return 0
            try:
                config = configuration(row.configuration)
            except (ValueError, TypeError, KeyError):
                return 0
            revision = session.scalar(
                select(ExceptionRuleRevision).where(
                    ExceptionRuleRevision.rule_id == row.id,
                    ExceptionRuleRevision.version == row.version,
                )
            )
            if (
                not revision
                or not revision.enabled
                or revision.configuration != config
                or revision.name != row.name
            ):
                return 0
            records = session.scalars(
                select(NMVSException)
                .where(
                    NMVSException.source_namespace == namespace,
                    NMVSException.id > row.cursor_id,
                )
                .order_by(NMVSException.id)
                .limit(BATCH_SIZE)
                .with_for_update()
            ).all()
            row.last_tick_at = datetime.now(UTC).replace(tzinfo=None)
            if not records:
                row.cursor_id = 0
                return 0
            findings = repeat.rca.participant_findings(
                session, [record.id for record in records], lock=True
            )
            done = 0
            for record in records:
                review = session.get(
                    ExceptionReview,
                    record.id,
                    with_for_update=True,
                    populate_existing=True,
                )
                ok, trace, proof, reason = assess(
                    session, record, review, config, findings=findings, lock=True
                )
                row.cursor_id = record.id
                row.evaluations += 1
                if not ok:
                    continue
                complete = config["action"] == "complete_a7_repeat"
                evidence = {
                    "rule_id": row.id,
                    "rule_version": row.version,
                    "rule_revision_id": revision.id,
                    "evaluator_version": EVALUATOR_VERSION,
                    "rule_configuration": config,
                    "conditions": trace,
                    "evidence": proof,
                    "origin": "business_rule",
                    "automatic": True,
                    "hub_status_changed": False,
                    "pack_state_changed": False,
                }
                if complete:
                    evidence.update(
                        basis="foreign_support_complete"
                        if proof["responsibility"] == "foreign"
                        else "observed_repeat_export"
                        if proof["operation"] == "EXPORTED"
                        else "observed_repeat_destroy",
                        closing_note=config.get("closing_note", ""),
                        closure_target="local",
                        hub_reason_mapping="not_reviewed",
                        responsibility=proof["responsibility"],
                        reason=reason,
                        resolved_at=row.last_tick_at.isoformat() + "Z",
                    )
                values = {
                    "status": "resolved" if complete else "to_do",
                    "cause": "Repeated operation on the same pack"
                    if complete
                    else "Exception rule match",
                    "findings": reason,
                    "next_action": "" if complete else "Review the exception manually.",
                    "due_date": None,
                    "review_reason": revision.reason,
                    "analysis": None if complete else {"exception_rule": evidence},
                    "resolution": evidence if complete else None,
                }
                reviews.save(
                    session,
                    record,
                    review.version if review else 0,
                    record.payload_hash,
                    values,
                    record.id,
                    actor=f"Exception rule {row.id} v{row.version}; {revision.actor}"[
                        :100
                    ],
                )
                session.flush()
                done += 1
            row.actions += done
            return done
    except (IntegrityError, StaleDataError):
        return 0


def tick(sessions):
    from app.portal.exception_queries import namespace

    # Retain legacy execution until a legacy configuration has been migrated.
    done = repeat.tick(sessions)
    with sessions() as session:
        ns = namespace(session)
        identifiers = session.scalars(
            select(ExceptionRule.id)
            .where(
                ExceptionRule.source_namespace == ns, ExceptionRule.enabled.is_(True)
            )
            .order_by(ExceptionRule.id)
            .limit(MAX_RULES)
        ).all()
    for identifier in identifiers:
        done += run_one(sessions, ns, identifier)
    return done
