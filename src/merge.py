"""Merge BookingRanges across multiple booking platforms for one property.

Two bookings on different platforms that touch the same date are a
double-booking — flag those for the operator but treat the date as
booked when computing availability.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable

from ical_parser import BookingRange


@dataclass(frozen=True)
class MergedRange:
    start: date
    end: date              # exclusive
    contributing_platforms: tuple[str, ...]
    double_booked: bool


def merge_ranges(ranges: Iterable[BookingRange]) -> list[MergedRange]:
    """Merge a list of BookingRanges into the minimum set of contiguous blocks.

    Two adjacent ranges (one ends the same day the next starts) merge into
    one contiguous block. Overlapping ranges produce a `double_booked=True`
    block covering the overlap.
    """
    sorted_ranges = sorted(ranges, key=lambda r: (r.start, r.end))
    if not sorted_ranges:
        return []

    out: list[MergedRange] = []
    cur_start = sorted_ranges[0].start
    cur_end = sorted_ranges[0].end
    cur_platforms: set[str] = {sorted_ranges[0].platform}
    cur_double = False

    for r in sorted_ranges[1:]:
        if r.start <= cur_end:
            # Touch or overlap — merge.
            if r.start < cur_end:
                cur_double = True   # overlap detected
            cur_end = max(cur_end, r.end)
            cur_platforms.add(r.platform)
        else:
            out.append(MergedRange(
                start=cur_start, end=cur_end,
                contributing_platforms=tuple(sorted(cur_platforms)),
                double_booked=cur_double,
            ))
            cur_start, cur_end = r.start, r.end
            cur_platforms = {r.platform}
            cur_double = False

    out.append(MergedRange(
        start=cur_start, end=cur_end,
        contributing_platforms=tuple(sorted(cur_platforms)),
        double_booked=cur_double,
    ))
    return out


def is_date_booked(merged: list[MergedRange], d: date) -> bool:
    for m in merged:
        if m.start <= d < m.end:
            return True
    return False
