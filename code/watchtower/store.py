"""Lab 4 (Chapter 16): keep history in SQLite, so the Live Map can be rebuilt and old sessions can be queried.

The observer hook's JSONL log is the source of truth: it is append-only and cheap. This module copies it into SQLite
incrementally. It remembers how many bytes of the log it has read, so running `ingest` again only reads new lines and
never stores an event twice. If the log was truncated or rotated (it is now shorter than the saved offset), it starts
again from the beginning of the new file.

Tables:
    events(ts, session_id, event, agent_id, agent_type, tool_name, notification_type, cwd)
    cursor(log_path, offset)
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

COLUMNS = ("ts", "session_id", "hook_event_name", "agent_id", "agent_type", "tool_name", "notification_type", "cwd")

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    ts REAL NOT NULL, session_id TEXT NOT NULL, event TEXT NOT NULL,
    agent_id TEXT, agent_type TEXT, tool_name TEXT, notification_type TEXT, cwd TEXT
);
CREATE INDEX IF NOT EXISTS events_session ON events (session_id, ts);
CREATE TABLE IF NOT EXISTS cursor (log_path TEXT PRIMARY KEY, offset INTEGER NOT NULL);
"""


def connect(db_path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(str(db_path))
    db.executescript(SCHEMA)
    return db


def ingest(db: sqlite3.Connection, log_path: Path) -> int:
    """Copy new events from the log into the database. Returns how many events were added."""
    log_path = Path(log_path)
    try:
        size = log_path.stat().st_size
    except OSError:
        return 0
    row = db.execute("SELECT offset FROM cursor WHERE log_path = ?", (str(log_path),)).fetchone()
    offset = row[0] if row else 0
    if offset > size:          # the log was truncated or rotated
        offset = 0
    added = 0
    with log_path.open("rb") as fh:
        fh.seek(offset)
        for raw in fh:
            if not raw.endswith(b"\n"):
                break          # a line still being written: read it next time
            offset += len(raw)
            try:
                event = json.loads(raw)
            except ValueError:
                continue
            if not isinstance(event, dict) or not event.get("session_id") or not event.get("hook_event_name"):
                continue
            db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                       tuple(event.get(name) for name in COLUMNS))
            added += 1
    db.execute("INSERT INTO cursor VALUES (?, ?) ON CONFLICT(log_path) DO UPDATE SET offset = excluded.offset",
               (str(log_path), offset))
    db.commit()
    return added


def events(db: sqlite3.Connection, session_id: str | None = None) -> list[dict]:
    """Events in the projector's input format, oldest first: feed them to projector.project()."""
    sql = f"SELECT ts, session_id, event, agent_id, agent_type, tool_name, notification_type, cwd FROM events"
    rows = db.execute(sql + (" WHERE session_id = ?" if session_id else "") + " ORDER BY ts",
                      (session_id,) if session_id else ()).fetchall()
    return [{name: value for name, value in zip(COLUMNS, row) if value is not None} for row in rows]


def history(db: sqlite3.Connection, limit: int = 20) -> list[dict]:
    """One row per session, most recent first: when it ran, how many prompts, tool calls and subagents."""
    rows = db.execute("""
        SELECT session_id, MIN(ts), MAX(ts),
               SUM(event = 'UserPromptSubmit'),
               SUM(event = 'PreToolUse' AND agent_id IS NULL),
               COUNT(DISTINCT CASE WHEN event = 'SubagentStart' THEN agent_id END),
               SUM(event = 'Notification' AND notification_type = 'permission_prompt')
        FROM events GROUP BY session_id ORDER BY MAX(ts) DESC LIMIT ?""", (limit,)).fetchall()
    keys = ("session_id", "first", "last", "prompts", "tool_calls", "subagents", "permission_prompts")
    return [dict(zip(keys, row)) for row in rows]
