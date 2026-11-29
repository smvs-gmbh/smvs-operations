"""Bounded, opt-in local reconciliation. Never writes to Hub or NMVS pack state."""

import re
from dataclasses import asdict
from datetime import timedelta

from sqlalchemy import func, or_, select

from app.domain.exceptions import review as reviews
from app.domain.investigations import pilot, rca
from app.domain.models import (
    AlertDeskSettings,
    AMSHubObservation,
    ExceptionReview,
    NMVSException,
)
from app.integration.sources import ams
from app.portal.exception_queries import namespace


def configure(session, *, enabled, interval, actor):
    if not 60 <= interval <= 86400:
        raise ValueError("Hub interval must be between 60 and 86,400 seconds.")
    row = session.get(AlertDeskSettings, 1, with_for_update=True)
    if not row:
        row = AlertDeskSettings(id=1, response_days=3, hub_policy_version=0)
        session.add(row)
    before = {
        "enabled": bool(row.hub_close_enabled),
        "interval": row.hub_poll_seconds or 300,
    }
    row.hub_close_enabled, row.hub_poll_seconds = enabled, interval
    row.hub_policy_version = (row.hub_policy_version or 0) + 1
    session.add(
        AMSHubObservation(
            checked_at=pilot.now(),
            source_version="",
            environment="local",
            state="configuration",
            data={
                "before": before,
                "after": {"enabled": enabled, "interval": interval},
                "actor": actor,
            },
        )
    )


def evidence(result):
    history = (
        None
        if result.history is None
        else [
            {**asdict(event), "at": event.at.isoformat() if event.at else None}
            for event in result.history
        ]
    )
    return {
        "alert_status": result.alert_status,
        "parties": list(result.parties),
        "history": history,
        "failure": result.failure,
    }


def apply(session, record, source_version, result, environment, *, policy_version):
    policy = session.get(
        AlertDeskSettings, 1, with_for_update=True, populate_existing=True
    )
    if (
        not policy
        or not policy.hub_close_enabled
        or policy.hub_policy_version != policy_version
    ):
        return "policy_changed"
    current = session.get(
        NMVSException, record.id, with_for_update=True, populate_existing=True
    )
    if (
        not current
        or current.payload_hash != source_version
        or current.unique_alert_id != record.unique_alert_id
        or current.source_namespace != namespace(session)
    ):
        return "source_changed"
    observation = AMSHubObservation(
        exception_id=current.id,
        checked_at=pilot.now(),
        source_version=source_version,
        environment=environment,
        state=result.state,
        data={"alert_id": current.unique_alert_id, **evidence(result)},
    )
    session.add(observation)
    session.flush()
    review = session.get(
        ExceptionReview, current.id, with_for_update=True, populate_existing=True
    )
    if result.state != "available" or result.alert_status not in {
        "Closed",
        "Open",
        "Under investigation",
        "Escalated",
        "New",
    }:
        return "observed"
    already_closed = rca.resolved_for_source(review, current)
    hub_owned = bool(review and (review.resolution or {}).get("origin") == "ams_hub")
    values = {key: getattr(review, key) if review else None for key in reviews.FIELDS}
    for key in ("cause", "findings", "next_action", "review_reason"):
        values[key] = values[key] or ""
    if result.alert_status == "Closed":
        if already_closed:
            return "observed"
        values.update(
            status="resolved",
            review_reason="Closure confirmed by AMS Hub.",
            resolution={
                "basis": rca.CLOSED_BASIS,
                "origin": "ams_hub",
                "observation": observation.id,
                "alert_ids": [current.unique_alert_id],
                "environment": environment,
                "source_version": source_version,
            },
        )
        action = "closed"
    elif already_closed and hub_owned:
        # Conservative response to external reopening: explicit NMVO review task.
        values.update(
            status="to_do",
            next_action="Review the reopened AMS Hub alert.",
            review_reason="AMS Hub no longer reports Closed; previous closure retained in audit history.",
            resolution=None,
        )
        action = "reopened_for_review"
    else:
        return "observed"
    reviews.save(
        session,
        current,
        review.version if review else 0,
        source_version,
        values,
        current.id,
        actor="AMS Hub reconciliation",
    )
    observation.data = {**observation.data, "local_action": action}
    return action


def tick(sessions, settings, *, lookup=None, limit=5):
    """Oldest observations first; closed cases stay eligible to detect reopening.

    One worker lease bounds concurrency. HTTP runs outside business transactions.
    The interval is a minimum per-alert refresh interval, not an import-latency SLA.
    """
    lookup = lookup or ams.lookup
    environment = settings.ams_hub_environment
    if not environment or (
        settings.environment != "production" and environment == "prd"
    ):
        return []
    with sessions() as session, session.begin():
        policy = session.get(AlertDeskSettings, 1, with_for_update=True)
        if (
            not policy
            or not policy.hub_close_enabled
            or (policy.hub_lease_until and policy.hub_lease_until > pilot.now())
        ):
            return []
        lease = (pilot.now() + timedelta(minutes=30)).replace(microsecond=0)
        policy.hub_lease_until = lease
        epoch = policy.hub_policy_version
        cutoff = pilot.now() - timedelta(seconds=policy.hub_poll_seconds)
        seen = (
            select(
                AMSHubObservation.exception_id,
                func.max(AMSHubObservation.checked_at).label("at"),
            )
            .where(AMSHubObservation.environment == environment)
            .group_by(AMSHubObservation.exception_id)
            .subquery()
        )
        query = (
            select(NMVSException)
            .outerjoin(seen, seen.c.exception_id == NMVSException.id)
            .where(
                NMVSException.source_namespace == namespace(session),
                or_(seen.c.at.is_(None), seen.c.at <= cutoff),
            )
            .order_by(seen.c.at.asc(), NMVSException.id.asc())
            .limit(min(max(limit, 1), 20))
        )
        records = [
            (
                row.id,
                row.unique_alert_id,
                row.payload_hash,
                session.get(ExceptionReview, row.id).version
                if session.get(ExceptionReview, row.id)
                else 0,
            )
            for row in session.scalars(query)
        ]
    actions = []
    try:
        for identifier, alert_id, source_version, review_version in records:
            if not re.fullmatch(r"[A-Za-z0-9-]{1,200}", alert_id or ""):
                result = ams.Investigation("unavailable", failure="identity")
            else:
                result = lookup(settings, alert_id)
            with sessions() as session, session.begin():
                record = session.get(NMVSException, identifier, with_for_update=True)
                review = session.get(ExceptionReview, identifier, with_for_update=True)
                # Never overwrite a staff decision that changed during HTTP retrieval.
                if (
                    not record
                    or record.unique_alert_id != alert_id
                    or (review.version if review else 0) != review_version
                ):
                    actions.append("review_changed")
                    continue
                actions.append(
                    apply(
                        session,
                        record,
                        source_version,
                        result,
                        environment,
                        policy_version=epoch,
                    )
                )
    finally:
        with sessions() as session, session.begin():
            policy = session.get(AlertDeskSettings, 1, with_for_update=True)
            if policy and policy.hub_lease_until == lease:
                policy.hub_lease_until = None
    return actions


def connection_ready(settings):
    environment = settings.ams_hub_environment
    if environment not in ams.ENDPOINTS or (
        settings.environment != "production" and environment == "prd"
    ):
        return False
    prefix = f"ams_{environment}_"
    endpoints = tuple(
        (getattr(settings, prefix + name) or "").removesuffix("/")
        for name in ("base_url", "token_url", "scope")
    )
    return bool(
        endpoints == ams.ENDPOINTS[environment]
        and getattr(settings, prefix + "client_id")
        and getattr(settings, prefix + "client_secret")
    )


def main():
    """Dedicated TEST worker without enabling automatic NMVS imports."""
    import argparse
    import signal
    import threading

    from app.core.config import get_settings
    from app.core.db.session import SessionFactory

    parser = argparse.ArgumentParser(
        description="Reconcile confirmed AMS Hub closures locally"
    )
    parser.add_argument(
        "--serve", action="store_true", help="Poll using the persisted opt-in policy"
    )
    args = parser.parse_args()
    if not args.serve:
        tick(SessionFactory, get_settings())
        return
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    while not stop.is_set():
        try:
            tick(SessionFactory, get_settings())
        except Exception:  # noqa: BLE001 - infrastructure retry without credential/driver diagnostics
            print(
                "Hub reconciliation failed; inspect service and database readiness.",
                flush=True,
            )
        stop.wait(30)


if __name__ == "__main__":
    main()
