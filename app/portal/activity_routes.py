from datetime import UTC, date, datetime, timedelta

from fastapi import APIRouter, HTTPException, Query, Request

from app.domain.models import LocalOrganisation
from app.portal.activity_periods import select_period
from app.portal.activity_queries import activity, namespace
from app.portal.routes import DbSession, templates

router = APIRouter()


def render(
    request,
    session,
    section,
    *,
    start,
    end,
    days,
    organisation,
    market,
    process,
    org_type,
    sort,
    day,
    org_record=None,
    period="",
    year=None,
    month=None,
    quarter=None,
    half=None,
):
    if section not in ("verification", "imt"):
        raise HTTPException(404, "Activity view not found.")
    yesterday = datetime.now(UTC).date() - timedelta(days=1)
    try:
        window = select_period(
            today=yesterday + timedelta(days=1),
            start=start,
            end=end,
            days=days,
            period=period,
            year=year,
            month=month,
            quarter=quarter,
            half=half,
        )
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    start, end = window["start"], window["end"]
    if day and not start <= day <= end:
        raise HTTPException(422, "Select a day within the reporting period.")
    if section == "imt" and (organisation or org_type):
        raise HTTPException(422, "IMT is analysed by market.")
    if section == "verification" and market:
        raise HTTPException(422, "Verification is analysed by organisation.")
    ctx = activity(
        session,
        section="Verification" if section == "verification" else "IMT Fulfilment",
        start=start,
        end=end,
        organisation=organisation,
        market=market,
        process=process,
        org_type=org_type,
        sort=sort,
        day=day,
        previous_start=window["previous_start"],
        previous_end=window["previous_end"],
        allow_comparison=not window["period_in_progress"],
    )
    return templates.TemplateResponse(
        request=request,
        name="activity.html",
        context={
            **ctx,
            **window,
            "title": "Activity",
            "active": "activity",
            "section": section,
            "start": start,
            "end": end,
            "organisation": organisation,
            "market": market,
            "process": process,
            "org_type": org_type,
            "sort": sort,
            "day": day,
            "org_record": org_record,
        },
    )


@router.get("/activity/{section}", include_in_schema=False)
def overview(
    request: Request,
    session: DbSession,
    section: str,
    start: date | None = None,
    end: date | None = None,
    days: int = Query(30, ge=1, le=366),
    organisation: str = Query("", max_length=100),
    market: str = Query("", max_length=100),
    process: str = Query("", max_length=255),
    org_type: str = Query("", max_length=100),
    sort: str = Query("count", pattern="^(count|exceptions|name|rate|delta)$"),
    day: date | None = None,
    period: str = Query("", max_length=12),
    year: int | None = Query(None, ge=2000, le=2100),
    month: int | None = Query(None, ge=1, le=12),
    quarter: int | None = Query(None, ge=1, le=4),
    half: int | None = Query(None, ge=1, le=2),
):
    return render(
        request,
        session,
        section,
        start=start,
        end=end,
        days=days,
        organisation=organisation,
        market=market,
        process=process,
        org_type=org_type,
        sort=sort,
        day=day,
        period=period,
        year=year,
        month=month,
        quarter=quarter,
        half=half,
    )


@router.get("/organisations/{organisation_id}/activity", include_in_schema=False)
def organisation_activity(
    request: Request,
    session: DbSession,
    organisation_id: int,
    start: date | None = None,
    end: date | None = None,
    days: int = Query(30, ge=1, le=366),
    process: str = Query("", max_length=255),
    sort: str = Query("count", pattern="^(count|exceptions|name|rate|delta)$"),
    day: date | None = None,
    period: str = Query("", max_length=12),
    year: int | None = Query(None, ge=2000, le=2100),
    month: int | None = Query(None, ge=1, le=12),
    quarter: int | None = Query(None, ge=1, le=4),
    half: int | None = Query(None, ge=1, le=2),
):
    org = session.get(LocalOrganisation, organisation_id)
    if not org or org.source_namespace != namespace(session):
        raise HTTPException(404, "Organisation not found.")
    return render(
        request,
        session,
        "verification",
        start=start,
        end=end,
        days=days,
        organisation=org.source_organisation_id,
        market="",
        process=process,
        org_type="",
        sort=sort,
        day=day,
        org_record=org,
        period=period,
        year=year,
        month=month,
        quarter=quarter,
        half=half,
    )
