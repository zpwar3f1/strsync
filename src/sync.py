"""End-to-end sync pipeline."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Optional

from compute import compute
from ical_parser import parse_ics_file
from merge import merge_ranges
from notion_updater import NotionUpdater


def run_sync(*,
              properties_config: Path,
              ical_dir: Path,
              updater: NotionUpdater,
              today: Optional[date] = None,
              horizon_months: int = 3) -> dict:
    """Run the daily sync over every property."""
    today = today or date.today()
    properties = json.loads(properties_config.read_text(encoding="utf-8"))

    results = []
    for prop in properties["properties"]:
        all_bookings = []
        for feed in prop["ical_feeds"]:
            ics_path = ical_dir / feed["file"]
            if not ics_path.exists():
                continue
            all_bookings.extend(parse_ics_file(ics_path, platform=feed["platform"]))

        merged = merge_ranges(all_bookings)
        availability = compute(merged, today=today, horizon_months=horizon_months)
        update_result = updater.update(
            page_id=prop["notion_page_id"],
            property_name=prop["name"],
            availability=availability,
        )
        results.append({
            "property": prop["name"],
            "notion_page_id": prop["notion_page_id"],
            "bookings_seen": len(all_bookings),
            "merged_blocks": len(merged),
            "next_available_date": availability.next_available_date.isoformat() if availability.next_available_date else None,
            "booked_through_date": availability.booked_through_date.isoformat() if availability.booked_through_date else None,
            "double_booked": availability.double_booked,
            "update_result": update_result,
        })

    return {"today": today.isoformat(), "results": results}
