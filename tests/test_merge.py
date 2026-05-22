"""Tests for cross-platform range merging."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ical_parser import BookingRange  # noqa: E402
from merge import merge_ranges  # noqa: E402


def _br(start, end, platform="airbnb"):
    return BookingRange(start=start, end=end, summary="", uid="", platform=platform)


def test_no_ranges():
    assert merge_ranges([]) == []


def test_disjoint_ranges_stay_separate():
    ranges = [
        _br(date(2026, 6, 1), date(2026, 6, 5)),
        _br(date(2026, 6, 10), date(2026, 6, 12)),
    ]
    out = merge_ranges(ranges)
    assert len(out) == 2
    assert all(not m.double_booked for m in out)


def test_overlap_detects_double_booking():
    ranges = [
        _br(date(2026, 6, 1), date(2026, 6, 5), platform="airbnb"),
        _br(date(2026, 6, 3), date(2026, 6, 7), platform="vrbo"),
    ]
    out = merge_ranges(ranges)
    assert len(out) == 1
    assert out[0].double_booked is True
    assert set(out[0].contributing_platforms) == {"airbnb", "vrbo"}
    assert out[0].start == date(2026, 6, 1)
    assert out[0].end == date(2026, 6, 7)


def test_adjacent_ranges_merge_without_double_book():
    ranges = [
        _br(date(2026, 6, 1), date(2026, 6, 5), platform="airbnb"),
        _br(date(2026, 6, 5), date(2026, 6, 8), platform="vrbo"),  # touches, no overlap
    ]
    out = merge_ranges(ranges)
    assert len(out) == 1
    assert out[0].double_booked is False
    assert out[0].start == date(2026, 6, 1)
    assert out[0].end == date(2026, 6, 8)
