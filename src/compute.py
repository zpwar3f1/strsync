"""Compute the fields written back to Notion."""
from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

from merge import MergedRange, is_date_booked


@dataclass
class PropertyAvailability:
    next_available_date: Optional[date]
    booked_through_date: Optional[date]
    month_grid: list[dict]       # one entry per month: {year, month, has_free, has_booked}
    contributing_platforms: list[str]
    double_booked: bool


def compute(merged: list[MergedRange], *,
             today: date,
             horizon_months: int = 3) -> PropertyAvailability:
    # next_available_date: first day from `today` that isn't covered.
    next_avail: Optional[date] = None
    horizon_end = _add_months(today, horizon_months)
    cursor = today
    while cursor < horizon_end:
        if not is_date_booked(merged, cursor):
            next_avail = cursor
            break
        cursor += timedelta(days=1)

    # booked_through_date: last day of the current contiguous booked block
    # that includes today. None if today is free.
    booked_through: Optional[date] = None
    if is_date_booked(merged, today):
        cursor = today
        while is_date_booked(merged, cursor):
            booked_through = cursor
            cursor += timedelta(days=1)

    # Monthly grid
    grid = []
    cur_year, cur_month = today.year, today.month
    for _ in range(horizon_months):
        first = date(cur_year, cur_month, 1)
        last_day = monthrange(cur_year, cur_month)[1]
        last = date(cur_year, cur_month, last_day)
        d = first
        has_free = False
        has_booked = False
        while d <= last:
            if is_date_booked(merged, d):
                has_booked = True
            else:
                has_free = True
            if has_free and has_booked:
                break
            d += timedelta(days=1)
        grid.append({
            "year": cur_year,
            "month": cur_month,
            "has_free": has_free,
            "has_booked": has_booked,
        })
        cur_year, cur_month = _advance_month(cur_year, cur_month)

    platforms = sorted({p for m in merged for p in m.contributing_platforms})
    double_booked = any(m.double_booked for m in merged)

    return PropertyAvailability(
        next_available_date=next_avail,
        booked_through_date=booked_through,
        month_grid=grid,
        contributing_platforms=platforms,
        double_booked=double_booked,
    )


def _add_months(d: date, n: int) -> date:
    year = d.year + (d.month - 1 + n) // 12
    month = (d.month - 1 + n) % 12 + 1
    last_day = monthrange(year, month)[1]
    return date(year, month, min(d.day, last_day))


def _advance_month(year: int, month: int) -> tuple[int, int]:
    if month == 12:
        return year + 1, 1
    return year, month + 1
