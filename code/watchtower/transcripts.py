"""Lab 2 (Chapter 16): token usage per session and per subagent, read from Claude Code transcripts.

Claude Code keeps one JSONL transcript per session under ~/.claude/projects/<project>/<session_id>.jsonl, and each
subagent's transcript in a nested folder: <session_id>/subagents/agent-<agent_id>.jsonl (see the SubagentStop hook's
`agent_transcript_path` in the hooks reference).

The transcript is a file format, not a published API: read it defensively. This module relies only on
`type == "assistant"` lines whose `message` carries an `id` and a `usage` object with the Messages API usage fields.
One API response can be written as several lines (one per content block) that repeat the same message id and the
same usage, so usage is counted once per message id.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

FIELDS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


@dataclass
class Usage:
    messages: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_input_tokens: int = 0
    cache_creation_input_tokens: int = 0

    def add(self, usage: dict) -> None:
        self.messages += 1
        for name in FIELDS:
            value = usage.get(name)
            if isinstance(value, int):
                setattr(self, name, getattr(self, name) + value)

    @property
    def total_input(self) -> int:
        """Everything the model read: fresh input + cache reads + cache writes."""
        return self.input_tokens + self.cache_read_input_tokens + self.cache_creation_input_tokens

    @property
    def cache_hit_rate(self) -> float:
        return self.cache_read_input_tokens / self.total_input if self.total_input else 0.0


@dataclass
class SessionUsage:
    session_id: str
    main: Usage = field(default_factory=Usage)
    subagents: dict[str, Usage] = field(default_factory=dict)

    @property
    def total(self) -> Usage:
        total = Usage()
        for part in [self.main, *self.subagents.values()]:
            total.messages += part.messages
            for name in FIELDS:
                setattr(total, name, getattr(total, name) + getattr(part, name))
        return total


def read_usage(path: Path) -> Usage:
    """Sum usage over the unique assistant messages of one transcript file. Bad lines are skipped."""
    usage, seen = Usage(), set()
    try:
        lines = path.open(encoding="utf-8", errors="replace")
    except OSError:
        return usage
    with lines:
        for line in lines:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if not isinstance(entry, dict) or entry.get("type") != "assistant":
                continue
            message = entry.get("message")
            if not isinstance(message, dict) or not isinstance(message.get("usage"), dict):
                continue
            key = message.get("id") or entry.get("uuid")
            if key in seen:
                continue
            seen.add(key)
            usage.add(message["usage"])
    return usage


def scan_project(project_dir: Path) -> list[SessionUsage]:
    """One SessionUsage per <session_id>.jsonl in a project folder, with its subagents."""
    sessions = []
    for transcript in sorted(Path(project_dir).glob("*.jsonl")):
        session = SessionUsage(session_id=transcript.stem, main=read_usage(transcript))
        for sub in sorted((transcript.parent / transcript.stem / "subagents").glob("agent-*.jsonl")):
            session.subagents[sub.stem.removeprefix("agent-")] = read_usage(sub)
        sessions.append(session)
    return sessions


def scan_all(projects_root: Path) -> dict[str, list[SessionUsage]]:
    """Every project under ~/.claude/projects (or another root)."""
    root = Path(projects_root)
    return {project.name: scan_project(project) for project in sorted(root.iterdir()) if project.is_dir()}
