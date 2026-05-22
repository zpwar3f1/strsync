"""Generate mock iCal feeds for 4 properties across 3 platforms.

Booking patterns are designed so the demo shows variety:
  - Beachside Cottage: heavily booked next 2 weeks (peak season)
  - Downtown Loft:     business-trip style (Mon-Thu blocks)
  - Mountain Chalet:   weekend-heavy bookings (Fri-Sun)
  - Lakeside Cabin:    a deliberate double-booking across Airbnb + VRBO
"""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ICAL_DIR = ROOT / "data" / "ical"
ICAL_DIR.mkdir(parents=True, exist_ok=True)

random.seed(7)

TODAY = date(2026, 5, 22)


def _ics(property_name: str, platform: str, bookings: list[tuple[date, date, str]]) -> str:
    """Build a minimal valid .ics document."""
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        f"PRODID:-//{platform}//STRSync Mock Feed//EN",
        f"X-WR-CALNAME:{property_name} - {platform}",
    ]
    for i, (start, end, summary) in enumerate(bookings):
        uid = f"{platform}-{property_name.replace(' ', '_')}-{i}@example.com"
        lines += [
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{datetime.now().strftime('%Y%m%dT%H%M%SZ')}",
            f"DTSTART;VALUE=DATE:{start.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{end.strftime('%Y%m%d')}",
            f"SUMMARY:{summary}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines)


def _write(filename: str, content: str) -> None:
    (ICAL_DIR / filename).write_text(content, encoding="utf-8")


# --- Beachside Cottage — heavily booked --------------------------------
beachside_airbnb = [
    (TODAY + timedelta(days=2), TODAY + timedelta(days=5), "Airbnb: 3-night stay"),
    (TODAY + timedelta(days=9), TODAY + timedelta(days=14), "Airbnb: 5-night stay"),
    (TODAY + timedelta(days=20), TODAY + timedelta(days=23), "Airbnb: 3-night stay"),
]
beachside_vrbo = [
    (TODAY + timedelta(days=14), TODAY + timedelta(days=18), "VRBO booking"),
]
beachside_booking = [
    (TODAY + timedelta(days=30), TODAY + timedelta(days=37), "Booking.com: 7-night"),
    (TODAY + timedelta(days=50), TODAY + timedelta(days=54), "Booking.com: 4-night"),
]
_write("beachside_airbnb.ics",  _ics("Beachside Cottage", "airbnb", beachside_airbnb))
_write("beachside_vrbo.ics",    _ics("Beachside Cottage", "vrbo", beachside_vrbo))
_write("beachside_booking.ics", _ics("Beachside Cottage", "booking.com", beachside_booking))


# --- Downtown Loft — business-trip pattern (Mon-Thu) ------------------
downtown_airbnb = []
d = TODAY + timedelta(days=3)
for _ in range(4):
    # Find next Monday
    while d.weekday() != 0:
        d += timedelta(days=1)
    downtown_airbnb.append((d, d + timedelta(days=3), "Airbnb: Mon-Thu business"))
    d += timedelta(days=14)
downtown_vrbo = [
    (TODAY + timedelta(days=25), TODAY + timedelta(days=28), "VRBO: Wed-Sat"),
]
downtown_booking = []
_write("downtown_airbnb.ics",  _ics("Downtown Loft", "airbnb", downtown_airbnb))
_write("downtown_vrbo.ics",    _ics("Downtown Loft", "vrbo", downtown_vrbo))
_write("downtown_booking.ics", _ics("Downtown Loft", "booking.com", downtown_booking))


# --- Mountain Chalet — weekend-heavy --------------------------------
mountain_airbnb = []
d = TODAY + timedelta(days=1)
for _ in range(5):
    while d.weekday() != 4:  # Friday
        d += timedelta(days=1)
    mountain_airbnb.append((d, d + timedelta(days=3), "Airbnb: weekend"))
    d += timedelta(days=14)
mountain_vrbo = [
    (TODAY + timedelta(days=55), TODAY + timedelta(days=60), "VRBO: 5-night"),
]
mountain_booking = []
_write("mountain_airbnb.ics",  _ics("Mountain Chalet", "airbnb", mountain_airbnb))
_write("mountain_vrbo.ics",    _ics("Mountain Chalet", "vrbo", mountain_vrbo))
_write("mountain_booking.ics", _ics("Mountain Chalet", "booking.com", mountain_booking))


# --- Lakeside Cabin — deliberate double-booking ------------------------
lakeside_airbnb = [
    (TODAY + timedelta(days=10), TODAY + timedelta(days=14), "Airbnb: 4-night"),
    (TODAY + timedelta(days=40), TODAY + timedelta(days=44), "Airbnb: 4-night"),
]
# VRBO overlaps Airbnb's first booking — DOUBLE BOOKED
lakeside_vrbo = [
    (TODAY + timedelta(days=12), TODAY + timedelta(days=15), "VRBO: 3-night — CONFLICT"),
]
lakeside_booking = [
    (TODAY + timedelta(days=60), TODAY + timedelta(days=67), "Booking.com: week"),
]
_write("lakeside_airbnb.ics",  _ics("Lakeside Cabin", "airbnb", lakeside_airbnb))
_write("lakeside_vrbo.ics",    _ics("Lakeside Cabin", "vrbo", lakeside_vrbo))
_write("lakeside_booking.ics", _ics("Lakeside Cabin", "booking.com", lakeside_booking))


count = len(list(ICAL_DIR.glob("*.ics")))
print(f"Wrote {count} mock iCal feeds to {ICAL_DIR}")
