"""Minimal iCal (.ics) parser.

The full iCal RFC is huge. This implementation handles the subset that
short-term rental platforms (Airbnb, VRBO, Booking.com) actually emit:
VEVENT blocks with DTSTART;VALUE=DATE / DTEND;VALUE=DATE.

We deliberately avoid pulling in `icalendar` or `vobject` as deps — the
parsing is small enough to do by hand and easier to debug.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


@dataclass(frozen=True)
class BookingRange:
    """A booked date range. End is *exclusive* (iCal convention)."""
    start: date
    end: date     # exclusive
    summary: str
    uid: str
    platform: str

    def __post_init__(self):
        if self.end <= self.start:
            raise ValueError(f"BookingRange.end must be > start ({self.start} -> {self.end})")

    def overlaps(self, other: "BookingRange") -> bool:
        return self.start < other.end and other.start < self.end

    def includes_date(self, d: date) -> bool:
        return self.start <= d < self.end


_LINE_FOLD = re.compile(r"\r?\n[ \t]")  # iCal line folding


def _unfold_lines(raw: str) -> list[str]:
    return _LINE_FOLD.sub("", raw).splitlines()


def _parse_date_value(value: str) -> date:
    # "20260601" or "20260601T000000Z" — we only need the date.
    value = value.strip()
    return datetime.strptime(value[:8], "%Y%m%d").date()


def parse_ics(text: str, *, platform: str) -> list[BookingRange]:
    """Parse iCal text and return all bookings as BookingRanges."""
    lines = _unfold_lines(text)
    bookings: list[BookingRange] = []
    in_event = False
    current: dict[str, str] = {}

    for line in lines:
        if line == "BEGIN:VEVENT":
            in_event = True
            current = {}
        elif line == "END:VEVENT" and in_event:
            in_event = False
            if "DTSTART" in current and "DTEND" in current:
                try:
                    start = _parse_date_value(current["DTSTART"])
                    end = _parse_date_value(current["DTEND"])
                    bookings.append(BookingRange(
                        start=start,
                        end=end,
                        summary=current.get("SUMMARY", ""),
                        uid=current.get("UID", ""),
                        platform=platform,
                    ))
                except (ValueError, KeyError):
                    # Skip malformed events
                    pass
        elif in_event:
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            # Strip parameters like "DTSTART;VALUE=DATE"
            key_core = key.split(";", 1)[0].upper()
            current[key_core] = value

    return bookings


def parse_ics_file(path: Path, *, platform: str) -> list[BookingRange]:
    return parse_ics(path.read_text(encoding="utf-8"), platform=platform)
