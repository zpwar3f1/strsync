"""End-to-end STRSync demo.

Reads the mock iCal feeds, merges bookings, computes Notion fields,
and (in dry-run) writes one JSON file per property showing exactly
what would be sent to the Notion API.
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from notion_updater import NotionUpdater  # noqa: E402
from sync import run_sync  # noqa: E402


def main() -> None:
    out_dir = ROOT / "data" / "notion"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    updater = NotionUpdater(dry_run=True, log_dir=out_dir)
    summary = run_sync(
        properties_config=ROOT / "config" / "properties.json",
        ical_dir=ROOT / "data" / "ical",
        updater=updater,
        today=date(2026, 5, 22),
        horizon_months=3,
    )

    print("=" * 64)
    print(f"STRSync run for {summary['today']}")
    print("=" * 64)
    print(f"{'Property':<22}{'Bookings':>10}{'Blocks':>8}{'NextAvail':>14}{'BookedThru':>14}{'Dbl?':>6}")
    for r in summary["results"]:
        print(f"{r['property']:<22}{r['bookings_seen']:>10}{r['merged_blocks']:>8}"
              f"{(r['next_available_date'] or '-'):>14}"
              f"{(r['booked_through_date'] or '-'):>14}"
              f"{('YES' if r['double_booked'] else 'no'):>6}")
    print()
    print("Notion update payloads written to data/notion/ (one .json per property).")
    print("Each file contains exactly what would be sent to notion.pages.update().")


if __name__ == "__main__":
    main()
