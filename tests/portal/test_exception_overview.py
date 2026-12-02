"""Overview totals must describe the same complete SQL selection as the list."""

import json

import pytest
from sqlalchemy import select

from app.domain.exceptions.mapping import publish_exceptions
from app.domain.models import ExceptionReview, NMVSException
from app.integration.artifacts.storage import utcnow
from tests.integration.exceptions.test_exceptions import NS, acquire, alert, page


@pytest.fixture
def overview(exceptions_portal):
    client, factory = exceptions_portal
    records = [alert(f"CH-base-{i:02}", errorCode="A7") for i in range(45)]
    records += [
        alert("DE-one", sourceMarket="DE"),
        alert("CH-later-done", alertDateTime="2026-10-20T10:20:30Z"),
        alert("CH-later-todo", alertDateTime="2026-10-20T10:20:30Z"),
        alert("CH-no-date", alertDateTime="not-a-date"),
    ]
    publish_exceptions(factory, acquire(factory, [page(records)]), NS)
    with factory.begin() as session:
        for record in session.scalars(select(NMVSException)):
            name = record.unique_alert_id
            done = name in {f"CH-base-{i:02}" for i in range(11)} or name in {
                "DE-one",
                "CH-later-done",
            }
            todo = name in {"CH-base-11", "CH-later-todo"}
            if done or todo:
                session.add(
                    ExceptionReview(
                        exception_id=record.id,
                        status="to_do" if todo else "resolved",
                        basis_payload_hash="b" * 64
                        if name == "CH-base-10"
                        else record.payload_hash,
                        cause="",
                        findings="",
                        next_action="Check pack" if todo else "",
                        review_reason="Synthetic retained decision",
                        updated_at=utcnow(),
                        resolution={"closing_note": "Keep this original note."}
                        if done
                        else None,
                    )
                )
    return client, factory


def get(client, **params):
    values = {
        "start": "2026-10-01",
        "end": "2026-10-10",
        "work_status": "all",
        "market": "CH",
        **params,
    }
    result = client.get("/exceptions", params=values)
    assert result.status_code == 200, result.text
    return result


def totals(response, total, opened, completed):
    context = response.context
    assert context["pagination"]["total"] == total
    assert context["pagination"]["local_open"] == opened
    assert context["pagination"]["local_completed"] == completed
    assert total == opened + completed


def test_totals_use_all_matching_pages_and_stale_decisions_remain_open(overview):
    client, factory = overview
    first = get(client)
    totals(first, 45, 35, 10)
    assert first.context["exception_total"] == 49
    assert len(first.context["rows"]) == 40
    second = get(client, page=2)
    totals(second, 45, 35, 10)
    assert len(second.context["rows"]) == 5
    assert "Retained total: 49" in first.text
    assert "Locally open" in first.text and "Locally completed" in first.text
    # Reading any page leaves original source and completion evidence untouched.
    with factory() as session:
        stale = session.scalar(
            select(NMVSException).where(NMVSException.unique_alert_id == "CH-base-10")
        )
        review = session.get(ExceptionReview, stale.id)
        assert review.status == "resolved" and review.basis_payload_hash == "b" * 64
        assert review.resolution["closing_note"] == "Keep this original note."


def test_status_search_market_empty_and_todo_date_semantics(overview):
    client, _ = overview
    totals(get(client, work_status="open"), 35, 35, 0)
    totals(get(client, work_status="resolved"), 10, 0, 10)
    totals(get(client, market="DE"), 1, 0, 1)
    totals(get(client, q="CH-base-10"), 1, 1, 0)
    totals(get(client, q="not-present"), 0, 0, 0)
    totals(get(client, work_status="to_do"), 2, 2, 0)
    totals(get(client, date_quality="unresolved"), 1, 1, 0)
    totals(get(client, response_status="not_requested"), 37, 37, 0)


def test_configure_view_conditions_and_sort_apply_to_overview_before_pagination(
    overview,
):
    client, _ = overview
    rules = [{"field": "c0", "operator": "contains", "value": "CH-base-0"}]
    result = get(
        client,
        tv_exceptions_rules=json.dumps(rules),
        tv_exceptions_sort="c0",
        tv_exceptions_direction="asc",
    )
    totals(result, 10, 0, 10)
    assert result.context["rows"][0]["record"].unique_alert_id == "CH-base-00"

    response_rules = [{"field": "c8", "operator": "equals", "value": "Not requested"}]
    totals(get(client, tv_exceptions_rules=json.dumps(response_rules)), 37, 37, 0)
