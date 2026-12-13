"""Chapter 13: alert when the nightly job did NOT run. Silence looks like "all fine"; this turns it into a message.

Run it from a different scheduler than the nightly job itself (another cron line, another machine, a CI schedule),
so one broken scheduler cannot silence both:

    python -m nightly.heartbeat --db nightly.sqlite3 --max-age-hours 26
"""

from __future__ import annotations

import argparse
import os
import sqlite3
import sys
import time

from .nightly import TENANT, http_post, notify


def last_run(db: str, tenant: str = TENANT) -> tuple[float | None, str | None]:
    """When the last job of the tenant was created, and its status. (None, None) if there is none or no db."""
    if not os.path.exists(db):
        return None, None
    row = sqlite3.connect(db).execute(
        "SELECT created, status FROM jobs WHERE tenant=? ORDER BY created DESC LIMIT 1", (tenant,)).fetchone()
    return (row[0], row[1]) if row else (None, None)


def check(db: str, max_age_hours: float, now: float | None = None) -> str | None:
    """None if healthy, else the alert text."""
    now = time.time() if now is None else now
    created, status = last_run(db)
    if created is None:
        return f"[nightly] HEARTBEAT: no nightly run recorded in {db}"
    age = (now - created) / 3600
    if age > max_age_hours:
        return f"[nightly] HEARTBEAT: last run {age:.0f} h ago (limit {max_age_hours:.0f} h), status {status}"
    if status in ("queued", "running") and age > 2:
        return f"[nightly] HEARTBEAT: run from {age:.1f} h ago is still {status}"
    return None


def main() -> None:
    parser = argparse.ArgumentParser(prog="heartbeat")
    parser.add_argument("--db", default="nightly.sqlite3")
    parser.add_argument("--max-age-hours", type=float, default=26)
    args = parser.parse_args()
    alert = check(args.db, args.max_age_hours)
    if alert:
        notify(alert, http_post, os.environ.get("NIGHTLY_WEBHOOK_URL"))
        sys.exit(1)
    print("[nightly] heartbeat ok")


if __name__ == "__main__":
    main()
