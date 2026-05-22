"""Tests for the iCal parser."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ical_parser import parse_ics  # noqa: E402


SAMPLE = """BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Test//EN
BEGIN:VEVENT
UID:abc@example.com
DTSTAMP:20260522T120000Z
DTSTART;VALUE=DATE:20260601
DTEND;VALUE=DATE:20260605
SUMMARY:Test booking
END:VEVENT
BEGIN:VEVENT
UID:def@example.com
DTSTAMP:20260522T120000Z
DTSTART;VALUE=DATE:20260610
DTEND;VALUE=DATE:20260612
SUMMARY:Another booking
END:VEVENT
END:VCALENDAR
"""


def test_parses_two_events():
    bookings = parse_ics(SAMPLE, platform="airbnb")
    assert len(bookings) == 2
    assert bookings[0].start == date(2026, 6, 1)
    assert bookings[0].end == date(2026, 6, 5)
    assert bookings[0].platform == "airbnb"
    assert bookings[1].uid == "def@example.com"


def test_skips_malformed_events():
    bad = """BEGIN:VCALENDAR
BEGIN:VEVENT
UID:incomplete@example.com
DTSTART;VALUE=DATE:20260601
END:VEVENT
END:VCALENDAR
"""
    # Missing DTEND — should be skipped silently.
    assert parse_ics(bad, platform="vrbo") == []


def test_booking_range_includes_date():
    bookings = parse_ics(SAMPLE, platform="airbnb")
    b = bookings[0]
    assert b.includes_date(date(2026, 6, 1)) is True
    assert b.includes_date(date(2026, 6, 4)) is True
    assert b.includes_date(date(2026, 6, 5)) is False  # end is exclusive
