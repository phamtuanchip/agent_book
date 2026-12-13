"""The logbook: jobs, events and spend in one SQLite file (stdlib only)."""

from __future__ import annotations

import json
import sqlite3
import threading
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


def locked(method):
    def wrapper(self, *args, **kwargs):
        with self.lock:
            return method(self, *args, **kwargs)
    wrapper.__name__, wrapper.__doc__ = method.__name__, method.__doc__
    return wrapper


class Ledger:
    def __init__(self, path: str = ":memory:"):
        # One connection shared by the gateway's threads and the dispatcher's loop, guarded by a lock.
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.lock = threading.RLock()
        self.db.executescript(SCHEMA)

    @locked
    def create_job(self, tenant: str, agent: str, prompt: str) -> Job:
        job = Job(id=uuid.uuid4().hex[:12], tenant=tenant, agent=agent, prompt=prompt)
        with self.db:
            self.db.execute(
                "INSERT INTO jobs VALUES (?,?,?,?,?,?)",
                (job.id, tenant, agent, prompt, job.status, time.time()),
            )
        return job

    @locked
    def set_status(self, job_id: str, status: str) -> None:
        with self.db:
            self.db.execute("UPDATE jobs SET status=? WHERE id=?", (status, job_id))

    @locked
    def status(self, job_id: str) -> str:
        row = self.db.execute("SELECT status FROM jobs WHERE id=?", (job_id,)).fetchone()
        return row[0] if row else "unknown"

    @locked
    def add_event(self, job_id: str, kind: str, data: dict | None = None) -> None:
        with self.db:
            self.db.execute(
                "INSERT INTO events (job_id, ts, kind, data) VALUES (?,?,?,?)",
                (job_id, time.time(), kind, json.dumps(data or {})),
            )

    @locked
    def events(self, job_id: str) -> list[tuple[str, dict]]:
        rows = self.db.execute(
            "SELECT kind, data FROM events WHERE job_id=? ORDER BY seq", (job_id,)
        )
        return [(kind, json.loads(data)) for kind, data in rows]

    @locked
    def record_cost(self, job_id: str, tenant: str, cost_usd: float) -> None:
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO spend VALUES (?,?,?)", (job_id, tenant, cost_usd)
            )

    @locked
    def spent(self, tenant: str) -> float:
        row = self.db.execute(
            "SELECT COALESCE(SUM(cost_usd), 0) FROM spend WHERE tenant=?", (tenant,)
        ).fetchone()
        return float(row[0])

    @locked
    def job(self, job_id: str) -> dict | None:
        row = self.db.execute("SELECT id, tenant, agent, status, created FROM jobs WHERE id=?", (job_id,)).fetchone()
        return dict(zip(("id", "tenant", "agent", "status", "created"), row)) if row else None

    @locked
    def jobs(self) -> list[tuple[str, str, str, str]]:
        return list(self.db.execute("SELECT id, tenant, agent, status FROM jobs ORDER BY created"))

    @locked
    def cost_report(self, since: float = 0.0) -> list[dict]:
        """Chapter 10's dashboard tile: per day and agent, how many jobs, how many failed, total and mean cost.

        Days are UTC. Jobs without a spend row (crashed before the runner returned) count with cost 0, so a
        failure that cost nothing still shows up as a failure."""
        rows = self.db.execute(
            """SELECT date(j.created, 'unixepoch') AS day, j.agent, COUNT(*),
                      SUM(j.status NOT IN ('succeeded', 'needs_approval', 'merged')),
                      COALESCE(SUM(s.cost_usd), 0), COALESCE(AVG(s.cost_usd), 0)
               FROM jobs j LEFT JOIN spend s ON s.job_id = j.id
               WHERE j.created >= ? AND j.status NOT IN ('queued', 'running')
               GROUP BY day, j.agent ORDER BY day, j.agent""", (since,)).fetchall()
        keys = ("day", "agent", "jobs", "failed", "cost_usd", "mean_cost_usd")
        return [dict(zip(keys, row)) for row in rows]

    @locked
    def event_time(self, job_id: str, kind: str) -> float | None:
        """When the first event of this kind was written for the job (for approval expiry)."""
        row = self.db.execute("SELECT MIN(ts) FROM events WHERE job_id=? AND kind=?", (job_id, kind)).fetchone()
        return row[0]
