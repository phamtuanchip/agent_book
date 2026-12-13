"""Lab 3 (Chapter 16): turn the observer hook's event log into the current state of every session.

Input: the JSONL written by code/hooks/observe.py, one event per line with `ts`, `session_id`, `hook_event_name` and,
when present, `agent_id`, `agent_type`, `tool_name`, `notification_type`, `cwd`.

Output: a Live Map. Each session has a state and its subagents:

    running   a prompt was submitted or a tool is in use
    waiting   Claude Code is waiting for the user (a permission prompt, a form, a background agent needing input)
    idle      the turn ended (Stop) or Claude Code reported the session idle
    ended     the session ended (SessionEnd)

A session that has been `running` with no new event for `stuck_after` seconds is flagged `stuck` (Chapter 11).

Hook events do not say which agent started a subagent, so subagents are listed flat under their session. Nested
trees need `parent_agent_id` from OpenTelemetry events (Lab 8).
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path

WAITING = {"permission_prompt", "elicitation_dialog", "elicitation_url_dialog", "agent_needs_input"}
RUNNING_EVENTS = {"UserPromptSubmit", "PreToolUse", "PostToolUse", "SubagentStart"}


@dataclass
class Agent:
    agent_id: str
    agent_type: str = ""
    state: str = "running"      # running | done
    started: float = 0.0
    last_seen: float = 0.0
    last_tool: str = ""
    tool_calls: int = 0


@dataclass
class Session:
    session_id: str
    state: str = "idle"
    cwd: str = ""
    started: float = 0.0
    last_seen: float = 0.0
    last_tool: str = ""
    tool_calls: int = 0
    subagents: dict[str, Agent] = field(default_factory=dict)
    stuck: bool = False

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id, "state": self.state, "stuck": self.stuck, "cwd": self.cwd,
            "started": self.started, "last_seen": self.last_seen, "last_tool": self.last_tool,
            "tool_calls": self.tool_calls,
            "subagents": [vars(agent) for agent in self.subagents.values()],
        }


def read_events(path: Path) -> list[dict]:
    """Events from a JSONL log. Missing file or bad lines are not errors: the map is just emptier."""
    events = []
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return events
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("session_id") and event.get("hook_event_name"):
            events.append(event)
    events.sort(key=lambda e: e.get("ts", 0))
    return events


def project(events: list[dict], now: float | None = None, stuck_after: float = 600) -> dict[str, Session]:
    """Fold events, in time order, into one Session per session id."""
    sessions: dict[str, Session] = {}
    for event in events:
        sid, name, ts = event["session_id"], event["hook_event_name"], float(event.get("ts", 0))
        session = sessions.get(sid)
        if session is None:
            session = sessions[sid] = Session(session_id=sid, started=ts)
        session.last_seen = ts
        session.cwd = event.get("cwd", session.cwd)
        agent_id = event.get("agent_id")
        tool = event.get("tool_name", "")

        if name == "SubagentStart" and agent_id:
            session.subagents[agent_id] = Agent(agent_id, event.get("agent_type", ""), "running", ts, ts)
        elif name == "SubagentStop" and agent_id:
            agent = session.subagents.setdefault(agent_id, Agent(agent_id, event.get("agent_type", ""), started=ts))
            agent.state, agent.last_seen = "done", ts
        elif agent_id and agent_id in session.subagents:
            agent = session.subagents[agent_id]   # an event fired inside a subagent
            agent.last_seen = ts
            if name == "PreToolUse":
                agent.last_tool, agent.tool_calls = tool, agent.tool_calls + 1

        if name == "PreToolUse" and not agent_id:
            session.last_tool, session.tool_calls = tool, session.tool_calls + 1

        if name in RUNNING_EVENTS:
            session.state = "running"
        elif name == "Notification":
            kind = event.get("notification_type", "")
            if kind in WAITING:
                session.state = "waiting"
            elif kind == "idle_prompt":
                session.state = "idle"
        elif name == "Stop":
            session.state = "idle"
        elif name == "SessionEnd":
            session.state = "ended"
            for agent in session.subagents.values():
                agent.state = "done"
        elif name == "SessionStart" and session.state == "ended":
            session.state = "idle"   # resumed

    now = time.time() if now is None else now
    for session in sessions.values():
        session.stuck = session.state == "running" and now - session.last_seen > stuck_after
    return sessions


def live_map(log_path: Path, now: float | None = None, stuck_after: float = 600) -> list[dict]:
    """Sessions as plain dicts, most recently active first, ready to serve as JSON."""
    sessions = project(read_events(log_path), now=now, stuck_after=stuck_after)
    return [s.to_dict() for s in sorted(sessions.values(), key=lambda s: s.last_seen, reverse=True)]
