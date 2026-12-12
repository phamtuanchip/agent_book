"""The logbook: jobs, events and spend in one SQLite file (stdlib only)."""

from __future__ import annotations

import json
import sqlite3
import time
import uuid

from .contracts import Job

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  id TEXT PRIMARY KEY, tenant TEXT NOT NULL, agent TEXT NOT NULL,
  prompt TEXT NOT NULL, status TEXT NOT NULL, created REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
  seq INTEGER PRIMARY KEY AUTOINCREMENT, job_id TEXT NOT NULL,
  ts REAL NOT NULL, kind TEXT NOT NULL, data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS spend (
  job_id TEXT PRIMARY KEY, tenant TEXT NOT NULL, cost_usd REAL NOT NULL
);
"""


class Ledger:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)

    def create_job(self, tenant: str, agent: str, prompt: str) -> Job:
        job = Job(id=uuid.uuid4().hex[:12], tenant=tenant, agent=agent, prompt=prompt)
        with self.db:
            self.db.execute(
                "INSERT INTO jobs VALUES (?,?,?,?,?,?)",
                (job.id, tenant, agent, prompt, job.status, time.time()),
            )
        return job

    def set_status(self, job_id: str, status: str) -> None:
        with self.db:
            self.db.execute("UPDATE jobs SET status=? WHERE id=?", (status, job_id))

    def status(self, job_id: str) -> str:
        row = self.db.execute("SELECT status FROM jobs WHERE id=?", (job_id,)).fetchone()
        return row[0] if row else "unknown"

    def add_event(self, job_id: str, kind: str, data: dict | None = None) -> None:
        with self.db:
            self.db.execute(
                "INSERT INTO events (job_id, ts, kind, data) VALUES (?,?,?,?)",
                (job_id, time.time(), kind, json.dumps(data or {})),
            )

    def events(self, job_id: str) -> list[tuple[str, dict]]:
        rows = self.db.execute(
            "SELECT kind, data FROM events WHERE job_id=? ORDER BY seq", (job_id,)
        )
        return [(kind, json.loads(data)) for kind, data in rows]

    def record_cost(self, job_id: str, tenant: str, cost_usd: float) -> None:
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO spend VALUES (?,?,?)", (job_id, tenant, cost_usd)
            )

    def spent(self, tenant: str) -> float:
        row = self.db.execute(
            "SELECT COALESCE(SUM(cost_usd), 0) FROM spend WHERE tenant=?", (tenant,)
        ).fetchone()
        return float(row[0])

    def jobs(self) -> list[tuple[str, str, str, str]]:
        return list(self.db.execute("SELECT id, tenant, agent, status FROM jobs ORDER BY created"))
