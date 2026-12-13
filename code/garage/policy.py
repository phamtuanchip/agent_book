"""Platform policy that does not depend on the model obeying (Chapter 7).

`bash_block_reason` is plain Python so it can be tested without any SDK.
`make_pre_tool_use_hook` wraps it in the Agent SDK's hook callback shape.
"""

from __future__ import annotations

import re
from typing import Any

from .contracts import Emit

BLOCKED = [
    (re.compile(r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r"), "recursive force delete"),
    (re.compile(r"\bgit\s+push\b.*(--force|-f\b)"), "force push"),
    (re.compile(r"\bgit\s+push\b.*\b(main|master)\b"), "push to the main branch"),
    (re.compile(r"\bcurl\b[^|]*\|\s*(ba)?sh\b"), "piping a download into a shell"),
    (re.compile(r"\b(printenv|env)\b\s*($|\|)"), "dumping environment variables"),
]


def bash_block_reason(command: str) -> str | None:
    for pattern, why in BLOCKED:
        if pattern.search(command):
            return why
    return None


def make_pre_tool_use_hook(emit: Emit):
    """Return an async PreToolUse callback for ClaudeAgentOptions(hooks=...)."""

    async def pre_tool_use(input_data: dict[str, Any], tool_use_id, context) -> dict[str, Any]:
        tool = input_data.get("tool_name", "")
        command = input_data.get("tool_input", {}).get("command", "")
        reason = bash_block_reason(command) if tool == "Bash" else None
        if reason:
            emit("tool.blocked", {"tool": tool, "reason": reason})
            return {
                "hookSpecificOutput": {
                    "hookEventName": input_data.get("hook_event_name", "PreToolUse"),
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"Blocked by platform policy: {reason}",
                }
            }
        emit("tool.called", {"tool": tool})
        return {}

    return pre_tool_use


def make_subagent_hooks(emit: Emit):
    """Exercise 7: SubagentStart / SubagentStop callbacks that put the agent tree into the job's event log.

    Only ids and types are recorded, never the subagent's transcript or last message (it may hold tenant data)."""

    async def start(input_data: dict[str, Any], tool_use_id, context) -> dict[str, Any]:
        emit("subagent.started", {"agent_id": input_data.get("agent_id"), "type": input_data.get("agent_type")})
        return {}

    async def stop(input_data: dict[str, Any], tool_use_id, context) -> dict[str, Any]:
        emit("subagent.stopped", {"agent_id": input_data.get("agent_id"), "type": input_data.get("agent_type")})
        return {}

    return start, stop


def agent_tree(events: list[tuple[str, dict]]) -> list[dict]:
    """Rebuild the tree from a job's events: one row per subagent, with whether it finished.

    Hook inputs carry no parent id, so with nested subagents this shows them flat under the main agent; the
    OpenTelemetry tree of chapter 16 (parent_agent_id) is the deeper view."""
    rows: dict[str, dict] = {}
    for kind, data in events:
        if kind == "subagent.started":
            rows[data["agent_id"]] = {"agent_id": data["agent_id"], "type": data.get("type"), "finished": False}
        elif kind == "subagent.stopped":
            rows.setdefault(data["agent_id"], {"agent_id": data["agent_id"], "type": data.get("type")})["finished"] = True
    return list(rows.values())
