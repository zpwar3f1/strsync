"""Tests for the availability field computation."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from compute import compute  # noqa: E402
from merge import MergedRange  # noqa: E402


TODAY = date(2026, 5, 22)


def test_next_available_when_today_booked():
    merged = [MergedRange(
        start=date(2026, 5, 22), end=date(2026, 5, 25),
        contributing_platforms=("airbnb",), double_booked=False,
    )]
    a = compute(merged, today=TODAY)
    assert a.next_available_date == date(2026, 5, 25)
    assert a.booked_through_date == date(2026, 5, 24)


def test_next_available_when_today_free():
    merged = [MergedRange(
        start=date(2026, 6, 1), end=date(2026, 6, 5),
        contributing_platforms=("airbnb",), double_booked=False,
    )]
    a = compute(merged, today=TODAY)
    assert a.next_available_date == TODAY  # today is free
    assert a.booked_through_date is None


def test_monthly_grid_marks_both_when_partially_booked():
    merged = [MergedRange(
        start=date(2026, 6, 10), end=date(2026, 6, 13),
        contributing_platforms=("airbnb",), double_booked=False,
    )]
    a = compute(merged, today=TODAY, horizon_months=3)
    # First month is May 2026 -- no booking from our merged range
    may = next(m for m in a.month_grid if m["month"] == 5 and m["year"] == 2026)
    assert may["has_free"] is True
    assert may["has_booked"] is False
    # June has booking + free days
    june = next(m for m in a.month_grid if m["month"] == 6 and m["year"] == 2026)
    assert june["has_free"] is True
    assert june["has_booked"] is True
