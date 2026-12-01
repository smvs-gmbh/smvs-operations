"""Calendar reporting windows, explicitly separate from rolling/custom day ranges."""

from calendar import month_name
from datetime import date, timedelta
from urllib.parse import urlencode


def month_start(year, month, shift=0):
    index = year * 12 + month - 1 + shift
    return date(index // 12, index % 12 + 1, 1)


def select_period(
    *,
    today,
    start=None,
    end=None,
    days=30,
    period="",
    year=None,
    month=None,
    quarter=None,
    half=None,
):
    yesterday = today - timedelta(days=1)
    mode = period or ("custom" if start is not None or end is not None else "rolling")
    if mode not in {"rolling", "custom", "month", "quarter", "half", "year"}:
        raise ValueError("Choose a supported reporting period.")
    year = year if year is not None else yesterday.year
    month = month if month is not None else yesterday.month
    quarter = quarter if quarter is not None else (yesterday.month - 1) // 3 + 1
    half = half if half is not None else (yesterday.month - 1) // 6 + 1
    if (
        not 2000 <= year <= 2100
        or not 1 <= month <= 12
        or not 1 <= quarter <= 4
        or half not in (1, 2)
    ):
        raise ValueError("Choose a valid year and calendar period.")
    calendar_end = None
    if mode in {"rolling", "custom"}:
        end = end or yesterday
        start = start or end - timedelta(days=days - 1)
        length = (end - start).days + 1
        previous_start, previous_end = (
            start - timedelta(days=length),
            start - timedelta(days=1),
        )
        label = (
            f"Last {length} complete UTC days" if mode == "rolling" else "Custom period"
        )
        query = {"period": mode, "start": start, "end": end, "days": days}
    else:
        months = {"month": 1, "quarter": 3, "half": 6, "year": 12}[mode]
        first_month = (
            month
            if mode == "month"
            else (quarter - 1) * 3 + 1
            if mode == "quarter"
            else (half - 1) * 6 + 1
            if mode == "half"
            else 1
        )
        start = month_start(year, first_month)
        calendar_end = month_start(year, first_month, months) - timedelta(days=1)
        end = min(calendar_end, yesterday)
        previous_start, previous_end = (
            month_start(year, first_month, -months),
            start - timedelta(days=1),
        )
        label = (
            f"{month_name[month]} {year}"
            if mode == "month"
            else f"Quarter {quarter} {year}"
            if mode == "quarter"
            else f"Half-year {half} {year}"
            if mode == "half"
            else f"Year {year}"
        )
        query = {
            "period": mode,
            "year": year,
            "month": month,
            "quarter": quarter,
            "half": half,
        }
    if end < start or (end - start).days > 365 or end > yesterday:
        raise ValueError("Select a period containing 1–366 complete UTC days; future days are unavailable.")
    return {
        "start": start,
        "end": end,
        "previous_start": previous_start,
        "previous_end": previous_end,
        "period_mode": mode,
        "period_label": label,
        "period_year": year,
        "period_month": month,
        "period_quarter": quarter,
        "period_half": half,
        "rolling_days": days,
        "calendar_end": calendar_end,
        "period_in_progress": bool(calendar_end and calendar_end > yesterday),
        "period_query": urlencode(query),
    }
