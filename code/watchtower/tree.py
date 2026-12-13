"""Lab 8 (Chapter 16): the agent tree, parent -> child -> grandchild, from Claude Code's OpenTelemetry events.

Hook events do not say which agent spawned a subagent. Claude Code's OpenTelemetry events do: a subagent's events
carry `agent_id`, and `parent_agent_id` names the agent that spawned (or last resumed) it; `parent_agent_id` is absent
when the parent is the main session (Claude Code v2.1.310 or later). `session.id` groups them by session.

Input: the OTLP JSON that an OpenTelemetry Collector's file exporter writes, one export request per line
({"resourceLogs": [{"resource": ..., "scopeLogs": [{"logRecords": [...]}]}]}); see code/otel/. Attributes are read
from both the resource and the record, the record winning.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

MAIN = "(main)"


def _value(v: dict):
    for key in ("stringValue", "intValue", "doubleValue", "boolValue"):
        if key in v:
            return v[key]
    return None


def _attributes(items: list | None) -> dict:
    return {a.get("key"): _value(a.get("value", {})) for a in items or [] if isinstance(a, dict)}


def records(lines) -> list[dict]:
    """Flatten OTLP JSON lines into one attribute dict per log record. Bad lines are skipped."""
    out = []
    for line in lines:
        try:
            request = json.loads(line)
        except ValueError:
            continue
        for resource_logs in request.get("resourceLogs", []) if isinstance(request, dict) else []:
            base = _attributes(resource_logs.get("resource", {}).get("attributes"))
            for scope in resource_logs.get("scopeLogs", []):
                for record in scope.get("logRecords", []):
                    out.append({**base, **_attributes(record.get("attributes"))})
    return out


@dataclass
class Node:
    agent_id: str
    agent_type: str = ""
    events: int = 0
    children: dict[str, "Node"] = field(default_factory=dict)


def build(recs: list[dict]) -> dict[str, Node]:
    """One tree per session id. A child seen before its parent gets a placeholder parent, filled in later."""
    trees: dict[str, Node] = {}
    nodes: dict[tuple[str, str], Node] = {}
    parent_of: dict[tuple[str, str], str] = {}
    for rec in recs:
        sid = str(rec.get("session.id") or "unknown")
        root = trees.setdefault(sid, Node(MAIN))
        agent = rec.get("agent_id")
        if not agent:
            root.events += 1
            continue
        node = nodes.setdefault((sid, agent), Node(agent))
        node.events += 1
        node.agent_type = node.agent_type or str(rec.get("agent.name") or rec.get("subagent_type") or "")
        if (sid, agent) not in parent_of:
            parent_of[(sid, agent)] = rec.get("parent_agent_id") or MAIN
    for (sid, agent), parent in parent_of.items():
        holder = trees[sid] if parent == MAIN else nodes.setdefault((sid, parent), Node(parent))
        holder.children[agent] = nodes[(sid, agent)]
    for (sid, agent), node in nodes.items():
        if (sid, agent) not in parent_of:      # a parent that never emitted an event itself: hang it under main
            trees[sid].children.setdefault(agent, node)
    return trees


def depth(node: Node) -> int:
    return 1 + max((depth(c) for c in node.children.values()), default=0)


def render(node: Node, indent: str = "") -> list[str]:
    label = f"{node.agent_id} {node.agent_type}".strip()
    lines = [f"{indent}{label}  ({node.events} events)"]
    for child in node.children.values():
        lines += render(child, indent + "    ")
    return lines


def from_file(path: Path) -> dict[str, Node]:
    with Path(path).open(encoding="utf-8", errors="replace") as fh:
        return build(records(fh))
