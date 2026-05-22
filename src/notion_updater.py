"""Notion property-row updater.

CRITICAL contract from the original brief: must update EXISTING rows
by `page_id`. Never creates rows. Never duplicates.

Production wiring uses the `notion-client` SDK; the dry-run mode here
writes the same payload to disk for inspection so the demo runs without
a Notion token.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from compute import PropertyAvailability


class NotionUpdater:
    def __init__(self, *,
                  notion_token: Optional[str] = None,
                  dry_run: bool = True,
                  log_dir: Optional[Path] = None):
        self.notion_token = notion_token
        self.dry_run = dry_run
        self.log_dir = Path(log_dir) if log_dir else None
        if self.log_dir:
            self.log_dir.mkdir(parents=True, exist_ok=True)
        self._client = None

    def update(self, *, page_id: str, property_name: str,
                availability: PropertyAvailability) -> dict:
        """Apply the computed availability to a Notion page by id."""
        properties = self._build_properties_payload(availability)

        if self.dry_run:
            self._log(page_id=page_id, property_name=property_name,
                       properties=properties, availability=availability)
            return {"page_id": page_id, "mode": "dry_run", "ok": True}

        client = self._client_or_raise()
        resp = client.pages.update(page_id=page_id, properties=properties)
        return {"page_id": page_id, "mode": "live", "ok": True,
                 "last_edited": resp.get("last_edited_time")}

    # --- Payload shape ----------------------------------------------------
    def _build_properties_payload(self, a: PropertyAvailability) -> dict:
        """Notion API properties payload shape."""
        props: dict = {}

        if a.next_available_date:
            props["next_available_date"] = {
                "date": {"start": a.next_available_date.isoformat()}
            }
        else:
            props["next_available_date"] = {"date": None}

        if a.booked_through_date:
            props["booked_through_date"] = {
                "date": {"start": a.booked_through_date.isoformat()}
            }
        else:
            props["booked_through_date"] = {"date": None}

        for cell in a.month_grid:
            yr_mo = f"{cell['year']:04d}_{cell['month']:02d}"
            props[f"month_{yr_mo}_free"] = {"checkbox": cell["has_free"]}
            props[f"month_{yr_mo}_booked"] = {"checkbox": cell["has_booked"]}

        props["platforms_synced"] = {
            "multi_select": [{"name": p} for p in a.contributing_platforms]
        }
        props["double_booked"] = {"checkbox": a.double_booked}
        props["last_synced_at"] = {
            "date": {"start": datetime.now().isoformat(timespec="seconds")}
        }

        return props

    # --- Dry-run logging --------------------------------------------------
    def _log(self, *, page_id: str, property_name: str,
              properties: dict, availability: PropertyAvailability) -> None:
        if not self.log_dir:
            return
        record = {
            "would_call": "notion.pages.update",
            "page_id": page_id,
            "property_name": property_name,
            "logged_at": datetime.now().isoformat(timespec="seconds"),
            "properties": properties,
            "availability_summary": {
                "next_available_date":
                    availability.next_available_date.isoformat() if availability.next_available_date else None,
                "booked_through_date":
                    availability.booked_through_date.isoformat() if availability.booked_through_date else None,
                "month_grid": availability.month_grid,
                "contributing_platforms": availability.contributing_platforms,
                "double_booked": availability.double_booked,
            },
        }
        out = self.log_dir / f"{page_id}.json"
        out.write_text(json.dumps(record, indent=2), encoding="utf-8")

    # --- Live wiring ------------------------------------------------------
    def _client_or_raise(self):  # pragma: no cover — live only
        if self._client is not None:
            return self._client
        try:
            from notion_client import Client  # type: ignore
        except ImportError as e:
            raise RuntimeError(
                "Install notion-client for live mode: pip install notion-client"
            ) from e
        if not self.notion_token:
            raise RuntimeError("NotionUpdater needs notion_token when dry_run=False")
        self._client = Client(auth=self.notion_token)
        return self._client
