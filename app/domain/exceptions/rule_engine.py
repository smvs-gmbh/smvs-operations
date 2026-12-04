"""Versioned exception rules with constrained actions and transactional local audit."""

from datetime import UTC, datetime
from time import monotonic

from sqlalchemy import and_, exists, or_, select, true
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

EVALUATOR_VERSION = 6
BATCH_SIZE = 100
MAX_RULES = 25
MAX_PASS_BATCHES = 32
PASS_SECONDS = 8


def configuration(value):
    if (
        not isinstance(value, dict)
        or not {
            "conditions",
            "action",
        }
        <= set(value)
        or set(value)
        - {"conditions", "action", "require_audit", "closing_note", "execution_order"}
    ):
        raise ValueError("Provide conditions and a supported action.")
    if value["action"] not in {
        "mark_for_review",
        "complete_local",
        "complete_a7_repeat",
    }:
        raise ValueError("Choose a supported local action.")
    # Old immutable snapshots may contain the retired flag. Validate its shape
    # for compatibility, but it no longer participates in eligibility.
    if "require_audit" in value and type(value["require_audit"]) is not bool:
        raise ValueError("Invalid historical configuration field.")
    order = value.get("execution_order")
    if order is not None and (type(order) is not int or not 1 <= order <= 2147483647):
        raise ValueError("Choose a valid execution order.")
    note = value.get("closing_note", "")
    if not isinstance(note, str) or len(note) > 1000:
        raise ValueError("Use a local closing note of up to 1,000 characters.")
    if value["action"] == "mark_for_review" and note.strip():
        raise ValueError("A closing note applies to local completion only.")
    if value["action"] == "complete_local" and not note.strip():
        raise ValueError("Provide a local closing note for local completion.")
    # Old three-key snapshots retain their exact shape for revision equality.
    return {**value, "conditions": conditions.validate(value["conditions"])}


def effective_configuration(value):
    return {key: item for key, item in value.items() if key != "require_audit"}


def save(
    session, namespace, identifier, version, *, name, config, enabled, actor, reason=""
):
    if not namespace or not isinstance(name, str) or not 1 <= len(name.strip()) <= 150:
        raise ValueError("Provide a rule name and a published source namespace.")
    if (
        type(enabled) is not bool
        or not actor
        or len(actor) > 100
        or not isinstance(reason, str)
        or len(reason) > 1000
    ):
        raise ValueError(
            "Record the author and an optional change note of up to 1,000 characters."
        )
    config = effective_configuration(configuration(config))
    from app.domain.models import IntelligenceRuleProgress

    session.get(IntelligenceRuleProgress, namespace, with_for_update=True)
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
    if (
        identifier
        and row.name == name.strip()
        and row.enabled == enabled
        and row.configuration == config
        and not reason.strip()
    ):
        return row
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
    if config["action"] == "complete_local":
        for field in conditions.MAPPED:
            raw = record.evidence or {}
            if field in raw and conditions.raw_value(
                record, field
            ) != conditions.retained_value(record, field):
                return (
                    False,
                    explanation,
                    None,
                    "Original and retained source values are inconsistent.",
                )
    # Common protection applies to both marking and closing. Marking must not replace work.
    if config["action"] == "complete_a7_repeat":
        policy = repeat.Policy()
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
    proof = {"source_version": record.payload_hash}
    reason = "Marked for manual review by exception rule."
    if config["action"] == "complete_local":
        reason = "Local processing completed under the configured exception rule. AMS Hub status unchanged."
        if conditions.uses_repeat_evidence(config["conditions"]):
            scope = repeat.rca.responsibility(session, record)
            if scope == "unconfirmed":
                return False, explanation, None, "Market responsibility is unconfirmed."
            proof["responsibility"] = scope
            proof["repeat_evidence"] = repeat.evaluate(record, repeat.Policy())[0]
    # Reuse collaboration guards without imposing A7-specific facts on marking rules.
    from app.domain.investigations import rca
    from app.domain.models import (
        AlertDeskAttachment,
        AlertDeskCaseUpdate,
        AlertDeskResponseRequest,
    )

    if collaboration is not None:
        blocked_reason = collaboration.get(record.id)
        return (
            (False, explanation, None, blocked_reason)
            if blocked_reason
            else (
                True,
                explanation,
                proof,
                reason,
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
        proof,
        reason,
    )


def preview(session, namespace, config, *, identifier=None):
    config = configuration(config)
    earlier = (
        precedence_rules(session, namespace, identifier)
        if identifier is not None
        else []
    )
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
            if ok:
                blocker = earlier_winner(
                    session, record, review, earlier, collaboration=collaboration
                )
                if blocker:
                    ok, reason = False, blocker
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


def candidate_filter(config):
    """Conservative SQL prefilter; the full evidence evaluator remains authoritative.

    Local completion rejects every raw/retained mismatch, so positive filters on
    mapped columns cannot exclude an executable completion. Other actions and
    unsupported branches deliberately fall back to the full candidate set.
    SQL collation may broaden matches; Python still checks exact source values.
    """
    if config["action"] != "complete_local":
        return true()

    def visit(node):
        if "all" in node:
            return and_(*(visit(child) for child in node["all"]))
        if "any" in node:
            return or_(*(visit(child) for child in node["any"]))
        attribute = conditions.MAPPED.get(node["field"])
        if attribute and node["operator"] in {"equals", "in"}:
            column = getattr(NMVSException, attribute)
            values = node["value"] if node["operator"] == "in" else [node["value"]]
            return column.in_(values)
        return true()

    return visit(config["conditions"])


def run_one(sessions, namespace, identifier, *, recent=False, progress=None):
    try:
        with sessions() as session, session.begin():
            # Namespace lock serialises concurrent workers before any rule/record locks.
            from app.domain.models import IntelligenceRuleProgress

            session.get(IntelligenceRuleProgress, namespace, with_for_update=True)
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
            earlier = precedence_rules(session, namespace, identifier, lock=True)
            # Resolved/review-marked records are protected regardless of payload age.
            # Keep all other manual/collaboration checks in assess(), under lock.
            protected = exists().where(
                ExceptionReview.exception_id == NMVSException.id,
                ExceptionReview.status.in_(["resolved", "to_do"]),
            )
            candidates = select(NMVSException).where(
                NMVSException.source_namespace == namespace,
                candidate_filter(config),
                ~protected,
            )
            backlog = session.scalars(
                candidates.where(NMVSException.id > row.cursor_id)
                .order_by(NMVSException.id)
                .limit(BATCH_SIZE)
                .with_for_update()
            ).all()
            newest = (
                session.scalars(
                    candidates.order_by(
                        NMVSException.last_observed_at.desc(), NMVSException.id.desc()
                    )
                    .limit(BATCH_SIZE)
                    .with_for_update()
                ).all()
                if recent
                else []
            )
            records = list(
                {record.id: record for record in [*newest, *backlog]}.values()
            )
            row.last_tick_at = datetime.now(UTC).replace(tzinfo=None)
            row.cursor_id = backlog[-1].id if backlog else 0
            if progress is not None:
                progress["more"] = len(backlog) == BATCH_SIZE
                progress["evaluated"] = len(records)
            if not records:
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
                row.evaluations += 1
                if not ok:
                    continue
                if earlier_winner(
                    session, record, review, earlier, findings=findings, lock=True
                ):
                    continue
                complete = config["action"] in {"complete_a7_repeat", "complete_local"}
                evidence = {
                    "rule_id": row.id,
                    "rule_name": row.name,
                    "executed_at": row.last_tick_at.isoformat() + "Z",
                    "execution_order": order_key(row)[0],
                    "configured_by": revision.actor,
                    "rule_version": row.version,
                    "rule_revision_id": revision.id,
                    "precedence": {
                        "strategy": "first_executable_by_execution_order",
                        "earlier_rules": [
                            {"id": item[0], "version": item[1]} for item in earlier
                        ],
                    },
                    "evaluator_version": EVALUATOR_VERSION,
                    "rule_configuration": effective_configuration(config),
                    "conditions": trace,
                    "evidence": proof,
                    "origin": "business_rule",
                    "automatic": True,
                    "hub_status_changed": False,
                    "pack_state_changed": False,
                }
                if "require_audit" in config:
                    evidence["stored_rule_configuration"] = config
                    evidence["retired_configuration_fields"] = ["require_audit"]
                if complete:
                    evidence.update(
                        basis="configured_local_completion"
                        if config["action"] == "complete_local"
                        else "foreign_support_complete"
                        if proof["responsibility"] == "foreign"
                        else "observed_repeat_export"
                        if proof["operation"] == "EXPORTED"
                        else "observed_repeat_destroy",
                        closing_note=config.get("closing_note", ""),
                        closure_target="local",
                        hub_reason_mapping="not_reviewed",
                        responsibility=proof.get("responsibility", "not_assessed"),
                        reason=reason,
                        resolved_at=row.last_tick_at.isoformat() + "Z",
                    )
                values = {
                    "status": "resolved" if complete else "to_do",
                    "cause": "Exception rule match"
                    if config["action"] == "complete_local"
                    else "Repeated operation on the same pack"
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


def order_key(row):
    value = (row.configuration or {}).get("execution_order", row.id)
    return (value if type(value) is int and value > 0 else row.id, row.id)


def ordered_rules(session, namespace, *, lock=False):
    query = (
        select(ExceptionRule)
        .where(ExceptionRule.source_namespace == namespace)
        .order_by(ExceptionRule.id)
        .limit(MAX_RULES)
    )
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    return sorted(session.scalars(query).all(), key=order_key)


def reorder(session, namespace, entries, *, actor):
    """All-or-nothing order update, serialised with workers and configuration edits."""
    from app.domain.models import IntelligenceRuleProgress

    session.get(IntelligenceRuleProgress, namespace, with_for_update=True)
    rows = ordered_rules(session, namespace, lock=True)
    if not isinstance(entries, list) or len(entries) != len(rows):
        raise repeat.PolicyChanged(
            "The rule list changed. Reload before saving the order."
        )
    if any(
        not isinstance(e, dict)
        or set(e) != {"id", "version"}
        or type(e["id"]) is not int
        or type(e["version"]) is not int
        for e in entries
    ):
        raise ValueError("Provide each rule and its current state once.")
    versions = {row.id: row.version for row in rows}
    if (
        len({e["id"] for e in entries}) != len(rows)
        or {e["id"]: e["version"] for e in entries} != versions
    ):
        raise repeat.PolicyChanged(
            "The rule list changed. Reload before saving the order."
        )
    by_id = {row.id: row for row in rows}
    if [e["id"] for e in entries] == [row.id for row in rows]:
        return
    for position, entry in enumerate(entries, 1):
        row = by_id[entry["id"]]
        progress = row.cursor_id, row.evaluations, row.actions, row.last_tick_at
        save(
            session,
            namespace,
            row.id,
            row.version,
            name=row.name,
            config={**row.configuration, "execution_order": position},
            enabled=row.enabled,
            actor=actor,
            reason="Execution order changed.",
        )
        row.cursor_id, row.evaluations, row.actions, row.last_tick_at = progress


def precedence_rules(session, namespace, identifier, *, lock=False):
    query = select(ExceptionRule).where(
        ExceptionRule.source_namespace == namespace, ExceptionRule.enabled.is_(True)
    )
    query = query.order_by(ExceptionRule.id).limit(MAX_RULES)
    rows = session.scalars(query.with_for_update() if lock else query).all()
    target = session.get(ExceptionRule, identifier) if identifier else None
    rows = sorted(rows, key=order_key)
    if target:
        rows = [row for row in rows if order_key(row) < order_key(target)]
    result = []
    for row in rows:
        revision = session.scalar(
            select(ExceptionRuleRevision).where(
                ExceptionRuleRevision.rule_id == row.id,
                ExceptionRuleRevision.version == row.version,
            )
        )
        try:
            config = configuration(row.configuration)
        except (ValueError, TypeError, KeyError):
            continue
        if (
            revision
            and revision.enabled
            and revision.name == row.name
            and revision.configuration == config
        ):
            result.append((row.id, row.version, config))
    return result


def earlier_winner(session, record, review, rules, **kwargs):
    for identifier, version, config in rules:
        ok, _, _, _ = assess(session, record, review, config, **kwargs)
        if ok:
            return f"Earlier rule {identifier} takes precedence; its action is {config['action']}."
    return None


def generic_configuration(config):
    """Expose the old A7 evidence contract as a condition, preserving its scope."""
    config = configuration(config)
    if config["action"] != "complete_a7_repeat":
        return config
    return {
        **config,
        "action": "complete_local",
        "conditions": {
            "all": [
                config["conditions"],
                {
                    "field": "verifiedRepeatEvidence",
                    "operator": "equals",
                    "value": True,
                },
            ]
        },
    }


def migrate_local_actions(session, *, actor):
    """Explicit audited data conversion; historical revisions/decisions are immutable."""
    converted = []
    from app.domain.models import IntelligenceRuleProgress

    namespaces = session.scalars(
        select(ExceptionRule.source_namespace)
        .distinct()
        .order_by(ExceptionRule.source_namespace)
    ).all()
    for namespace in namespaces:
        session.get(IntelligenceRuleProgress, namespace, with_for_update=True)
    rows = session.scalars(
        select(ExceptionRule).order_by(ExceptionRule.id).with_for_update()
    ).all()
    for row in rows:
        if row.configuration.get("action") != "complete_a7_repeat":
            continue
        config = generic_configuration(row.configuration)
        # Imported historical policies may have no note: preserve their optional note
        # behaviour through compatibility, rather than inventing a case closing note.
        if not config.get("closing_note", "").strip():
            continue
        progress = row.cursor_id, row.evaluations, row.actions, row.last_tick_at
        save(
            session,
            row.source_namespace,
            row.id,
            row.version,
            name=row.name,
            config=config,
            enabled=row.enabled,
            actor=actor,
            reason="Assign existing A7 rule to generic local completion; retain its conditions, evidence checks, closing note and progress.",
        )
        row.cursor_id, row.evaluations, row.actions, row.last_tick_at = progress
        converted.append(row.id)
    return converted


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
    with sessions() as session:
        identifiers = [
            row.id for row in ordered_rules(session, ns) if row.id in identifiers
        ]
    for identifier in identifiers:
        done += run_one(sessions, ns, identifier)
    return done


def run_pending(
    sessions, *, stop=None, time_budget=PASS_SECONDS, max_batches=MAX_PASS_BATCHES
):
    """Fair bounded catch-up, committing between batches and respecting shutdown.

    Each rule gets one recent-observation lane before its ID-ordered backlog.
    A full cycle is revisited on later polls, covering changed older source rows
    without a schema/configuration migration. A blocked or invalid rule cannot
    keep the catch-up loop busy indefinitely.
    """
    from app.portal.exception_queries import namespace

    if stop is not None and stop.is_set():
        return 0
    started = monotonic()
    done = repeat.tick(sessions)
    with sessions() as session:
        ns = namespace(session)
        # Oldest-served first avoids starvation when the time budget expires.
        # Action precedence still uses configured order inside every transaction.
        active = [row for row in ordered_rules(session, ns) if row.enabled][:MAX_RULES]
        active.sort(
            key=lambda row: (
                row.last_tick_at.isoformat() if row.last_tick_at else "",
                order_key(row),
            )
        )
        pending = [row.id for row in active]
    batches = 0
    first = set(pending)
    while pending and batches < max_batches:
        if (stop is not None and stop.is_set()) or monotonic() - started >= time_budget:
            break
        identifier = pending.pop(0)
        progress = {}
        done += run_one(
            sessions, ns, identifier, recent=identifier in first, progress=progress
        )
        first.discard(identifier)
        batches += 1
        if progress.get("more"):
            pending.append(identifier)
    return done
