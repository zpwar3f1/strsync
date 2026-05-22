# STRSync — Short-Term Rental Notion Calendar Sync

Scheduled job that keeps a Notion property database in sync with each property's live booking calendar. Designed to drop into Make.com as a scenario; the Python prototype here implements the same logic for testing.

## What this repo demonstrates

The original Upwork brief specified a Make.com scenario that:
- Runs every morning
- Reads each property's iCal feed
- Updates that property's existing Notion row (no new rows)
- Writes `next_available_date`, `booked_through_date`, and monthly free/booked checkboxes

The hard parts — multi-platform iCal merging, date math, and idempotent Notion updates by record ID — are implemented in Python here. The Make scenario calls this as an HTTP webhook or the equivalent logic runs as the Make modules described below.

## Architecture

```mermaid
graph LR
  CRON[Make.com:<br/>daily 6am trigger] --> ITER[Iterate<br/>properties]
  ITER --> ICAL[HTTP:<br/>fetch iCal per platform]
  ICAL --> MERGE[Merge ranges<br/>across platforms]
  MERGE --> COMP[Compute fields<br/>next avail / booked through / month grid]
  COMP --> UPD[Notion API:<br/>update existing row]

  subgraph "This repo"
    ICAL
    MERGE
    COMP
  end
```

## Computed fields per property

| Field | Meaning |
| --- | --- |
| `next_available_date` | First date with no booking on any platform |
| `booked_through_date` | Last date in the current contiguous booked block from today |
| `month_<n>_free` | Checkbox: month N has at least one free day |
| `month_<n>_booked` | Checkbox: month N has at least one booked day |
| `last_synced_at` | UTC timestamp of the last successful update |
| `platforms_synced` | Multi-select: which iCal sources contributed |

The grid covers the next **3 months** by default — configurable.

## Idempotency

Critical requirement from the brief: never create duplicate rows. The Notion updater always **updates by `page_id`**. If a property record is missing in Notion, the sync logs an error and skips it (manual onboarding required).

## Layout

```
strsync/
  README.md
  config/
    properties.json          # Property -> iCal feeds + Notion page_id map
    sync_config.json         # Horizon months, timezone, log retention
  src/
    ical_parser.py           # Parse .ics into date ranges
    merge.py                 # Merge ranges across platforms
    compute.py               # next_available / booked_through / month grid
    notion_updater.py        # Idempotent Notion update (mocked + real shapes)
    sync.py                  # Pipeline
  data/
    ical/                    # Mock .ics feeds per property
    notion/                  # Mock Notion DB snapshot + write log
  scripts/
    run_sync.py              # End-to-end demo
  tests/
    test_ical.py
    test_merge.py
    test_compute.py
```

## Quick start (one click)

- **Windows**: double-click `start.bat`
- **Mac / Linux**: `chmod +x start.sh && ./start.sh`

Creates a virtual env, installs deps, generates 12 mock iCal feeds, runs the sync.

## Manual run

```powershell
python -m pip install -r requirements.txt
python scripts\seed_data.py
python scripts\run_sync.py
```

This reads the mock iCal feeds for 4 properties across 3 booking platforms each, merges the ranges, computes the fields, and writes the would-be Notion update payloads to `data\notion\write_log.json`.

## Going live in Make.com

| Make module | What it does |
| --- | --- |
| **Scheduler** | Daily 6am trigger |
| **Iterator** | Loop over property records in Notion |
| **HTTP × N** | One GET per platform's iCal URL for the property |
| **Custom script** | Call this repo's `/sync` endpoint (or paste the merge+compute logic into a Make function) |
| **Notion: Update Database Item** | Apply the computed fields by `page_id` |

The Notion integration was already authenticated in the client's Make workspace — only this calendar layer needed building, per the original brief.

## Status

- iCal parser + multi-platform merge: built + tested
- Field computation (next avail, booked through, monthly grid): built + tested
- Notion update payloads: built (dry-run writes to JSON for inspection)
- 4 mock properties × 3 platforms = 12 mock iCal feeds: built
- 8 tests passing
