"""Exercise 5 (Chapter 19, Chapter 11): a SessionStore on SQLite, so a job can resume on another worker.

The Agent SDK writes each session's transcript locally and, with `session_store=`, mirrors every batch to this store;
`resume=session_id` then loads it back on any host that runs from a matching working directory. Implements the
required `append` and `load` and the optional `list_sessions`, `list_session_summaries`, `delete` and `list_subkeys`,
as the SDK's session-storage docs describe, and passes the SDK's own conformance suite (see tests).

SQLite is a stand-in for the database you already run; the shape (entries in order, keyed by project, session and
subpath; a summary row maintained on append) carries over to Postgres or a key-value store.
"""

from __future__ import annotations

import json
import sqlite3
import threading
import time

from claude_agent_sdk import fold_session_summary

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    project_key TEXT NOT NULL, session_id TEXT NOT NULL, subpath TEXT NOT NULL DEFAULT '',
    seq INTEGER PRIMARY KEY AUTOINCREMENT, entry TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS entries_key ON entries (project_key, session_id, subpath, seq);
CREATE TABLE IF NOT EXISTS sessions (
    project_key TEXT NOT NULL, session_id TEXT NOT NULL, subpath TEXT NOT NULL DEFAULT '', mtime INTEGER NOT NULL,
    PRIMARY KEY (project_key, session_id, subpath)
);
CREATE TABLE IF NOT EXISTS summaries (
    project_key TEXT NOT NULL, session_id TEXT NOT NULL, summary TEXT NOT NULL,
    PRIMARY KEY (project_key, session_id)
);
"""


class SQLiteSessionStore:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.executescript(SCHEMA)
        self.lock = threading.Lock()          # serializes read-fold-write of the summary, as the docs require
        self.last_mtime = 0

    def _mtime(self) -> int:
        now = int(time.time() * 1000)
        self.last_mtime = now if now > self.last_mtime else self.last_mtime + 1   # strictly increasing
        return self.last_mtime

    async def append(self, key, entries) -> None:
        pk, sid, sub = key["project_key"], key["session_id"], key.get("subpath") or ""
        with self.lock, self.db:
            self.db.executemany("INSERT INTO entries (project_key, session_id, subpath, entry) VALUES (?,?,?,?)",
                                [(pk, sid, sub, json.dumps(e)) for e in entries])
            mtime = self._mtime()
            self.db.execute("INSERT OR REPLACE INTO sessions VALUES (?,?,?,?)", (pk, sid, sub, mtime))
            if not sub:                       # subagent transcripts do not feed the main summary
                row = self.db.execute("SELECT summary FROM summaries WHERE project_key=? AND session_id=?",
                                      (pk, sid)).fetchone()
                folded = fold_session_summary(json.loads(row[0]) if row else None, key, entries)
                folded["mtime"] = mtime
                self.db.execute("INSERT OR REPLACE INTO summaries VALUES (?,?,?)", (pk, sid, json.dumps(folded)))

    async def load(self, key):
        pk, sid, sub = key["project_key"], key["session_id"], key.get("subpath") or ""
        with self.lock:
            known = self.db.execute("SELECT 1 FROM sessions WHERE project_key=? AND session_id=? AND subpath=?",
                                    (pk, sid, sub)).fetchone()
            if not known:
                return None
            rows = self.db.execute("SELECT entry FROM entries WHERE project_key=? AND session_id=? AND subpath=? "
                                   "ORDER BY seq", (pk, sid, sub)).fetchall()
        return [json.loads(r[0]) for r in rows]

    async def list_sessions(self, project_key: str):
        with self.lock:
            rows = self.db.execute("SELECT session_id, mtime FROM sessions WHERE project_key=? AND subpath=''",
                                   (project_key,)).fetchall()
        return [{"session_id": sid, "mtime": mtime} for sid, mtime in rows]

    async def list_session_summaries(self, project_key: str):
        with self.lock:
            rows = self.db.execute("SELECT summary FROM summaries WHERE project_key=?", (project_key,)).fetchall()
        return [json.loads(r[0]) for r in rows]

    async def delete(self, key) -> None:
        pk, sid, sub = key["project_key"], key["session_id"], key.get("subpath")
        with self.lock, self.db:
            if sub:                           # one subagent transcript only
                for table in ("entries", "sessions"):
                    self.db.execute(f"DELETE FROM {table} WHERE project_key=? AND session_id=? AND subpath=?",
                                    (pk, sid, sub))
            else:                             # the main key cascades to every subkey and the summary
                for table in ("entries", "sessions", "summaries"):
                    self.db.execute(f"DELETE FROM {table} WHERE project_key=? AND session_id=?", (pk, sid))

    async def list_subkeys(self, key):
        with self.lock:
            rows = self.db.execute("SELECT subpath FROM sessions WHERE project_key=? AND session_id=? AND subpath!=''",
                                   (key["project_key"], key["session_id"])).fetchall()
        return [r[0] for r in rows]
