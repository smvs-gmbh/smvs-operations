"""Separate local decisions, observed Hub facts and future reason mapping. No I/O."""

from datetime import UTC, datetime

HUB_STATUSES = {
    "Closed",
    "New",
    "Active",
    "Open",
    "UnderInvestigation",
    "Under investigation",
    "Escalated",
}


def summary(
    record,
    review=None,
    *,
    environment=None,
    investigation=None,
    checked_at=None,
    observation=None,
):
    valid = bool(review and review.basis_payload_hash == record.payload_hash)
    resolved = bool(valid and review.status == "resolved")
    decision = review.resolution or {} if resolved else {}
    market = getattr(record, "source_market", "") or ""
    support = decision.get("basis") == "foreign_support_complete" or (
        resolved
        and len(market) == 2
        and market.isascii()
        and market.isalpha()
        and market.isupper()
        and market not in {"CH", "EU", "XX"}
    )
    local = (
        "Support completed locally"
        if resolved and support
        else "Completed locally"
        if resolved
        else "Needs review"
        if review and not valid
        else "To do"
        if review and review.status == "to_do"
        else "Open"
    )
    result = {
        "local_label": local,
        "local_completed": resolved,
        "hub_label": "Not verified",
        "hub_closed": None,
        "hub_checked_at": None,
        "hub_environment": environment.upper() if environment else None,
        "hub_evidence": "",
        "transmission_label": "No Hub closure request sent by this rule"
        if resolved
        and decision.get("origin") == "business_rule"
        and decision.get("hub_status_changed") is False
        else "No Hub closure request recorded for this local decision"
        if resolved
        else "",
        "closing_note": decision.get("closing_note") or "",
        "mapping_label": "Not reviewed — local note only"
        if decision.get("closing_note")
        else "No local closing note recorded",
        "rule_id": decision.get("rule_id"),
        "rule_version": decision.get("rule_version"),
        "source_changed": bool(review and not valid),
    }
    if investigation is not None and environment:
        if (
            investigation.state == "available"
            and investigation.alert_status in HUB_STATUSES
        ):
            result.update(
                hub_label=f"{investigation.alert_status} observed",
                hub_closed=investigation.alert_status == "Closed",
                hub_checked_at=checked_at,
                hub_evidence="Read-only lookup for this page. This is not a closure request.",
            )
        else:
            result["hub_evidence"] = "Latest lookup did not confirm a Hub status."
        return result
    if observation is not None and environment:
        data = observation.data or {}
        if (
            observation.exception_id == record.id
            and observation.source_version == record.payload_hash
            and observation.environment == environment
            and data.get("alert_id") == record.unique_alert_id
        ):
            if (
                observation.state == "available"
                and data.get("alert_status") in HUB_STATUSES
            ):
                status = data["alert_status"]
                result.update(
                    hub_label=f"{status} observed",
                    hub_closed=status == "Closed",
                    hub_checked_at=observation.checked_at,
                    hub_evidence="Last background observation. Refresh to check the current Hub status.",
                )
            else:
                result["hub_evidence"] = (
                    "Latest background observation did not confirm a Hub status."
                )
            return result
    # Historic Hub-origin decisions are not proof of today's status and never imply a write.
    if (
        resolved
        and environment
        and decision.get("origin") == "ams_hub"
        and decision.get("environment") == environment
        and decision.get("source_version") == record.payload_hash
        and record.unique_alert_id in (decision.get("alert_ids") or [])
        and type(decision.get("observation")) is int
    ):
        result.update(
            hub_label="Closure previously confirmed",
            hub_closed=True,
            hub_evidence="Historical evidence behind the local decision. Refresh to check the current Hub status.",
        )
    return result


def utc_label(value):
    if not isinstance(value, datetime):
        return ""
    return (
        value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
    ).strftime("%Y-%m-%d %H:%M:%S UTC")
