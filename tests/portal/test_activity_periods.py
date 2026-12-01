from datetime import date

import pytest

from app.portal.activity_periods import select_period


@pytest.mark.parametrize(
    "mode,values,start,end,previous_start,previous_end",
    [
        (
            "month",
            {"year": 2026, "month": 11},
            date(2026, 11, 1),
            date(2026, 11, 30),
            date(2026, 10, 1),
            date(2026, 10, 31),
        ),
        (
            "quarter",
            {"year": 2026, "quarter": 3},
            date(2026, 7, 1),
            date(2026, 9, 30),
            date(2026, 4, 1),
            date(2026, 6, 30),
        ),
        (
            "half",
            {"year": 2026, "half": 1},
            date(2026, 1, 1),
            date(2026, 6, 30),
            date(2025, 7, 1),
            date(2025, 12, 31),
        ),
        (
            "year",
            {"year": 2024},
            date(2024, 1, 1),
            date(2024, 12, 31),
            date(2023, 1, 1),
            date(2023, 12, 31),
        ),
    ],
)
def test_calendar_boundaries_include_leap_year_and_previous_calendar_period(
    mode, values, start, end, previous_start, previous_end
):
    result = select_period(today=date(2026, 12, 1), period=mode, **values)
    assert (result["start"], result["end"]) == (start, end)
    assert (result["previous_start"], result["previous_end"]) == (
        previous_start,
        previous_end,
    )
    assert result["period_in_progress"] is False


def test_default_is_last_30_complete_days_and_custom_dates_stay_compatible():
    result = select_period(today=date(2026, 12, 1))
    assert (result["start"], result["end"]) == (date(2026, 11, 1), date(2026, 11, 30))
    assert result["period_mode"] == "rolling"
    assert result["previous_start"] == date(2026, 10, 2)
    result = select_period(
        today=date(2026, 12, 1), start=date(2026, 8, 1), end=date(2026, 8, 3)
    )
    assert result["period_mode"] == "custom" and result["previous_end"] == date(
        2026, 7, 31
    )


def test_current_period_stops_at_yesterday_and_future_period_is_rejected():
    result = select_period(today=date(2026, 12, 1), period="year", year=2026)
    assert result["period_in_progress"] and result["end"] == date(2026, 11, 30)
    assert result["calendar_end"] == date(2026, 12, 31)
    with pytest.raises(ValueError):
        select_period(today=date(2026, 12, 1), period="month", year=2027, month=1)


@pytest.mark.parametrize(
    "values",
    [
        {"period": "bad"},
        {"period": "quarter", "quarter": 5},
        {"period": "half", "half": 0},
        {"period": "month", "month": 13},
        {"start": date(2024, 1, 1), "end": date(2026, 11, 1)},
    ],
)
def test_invalid_periods_rejected(values):
    with pytest.raises(ValueError):
        select_period(today=date(2026, 12, 1), **values)
