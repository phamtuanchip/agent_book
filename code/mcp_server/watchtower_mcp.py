#!/usr/bin/env python3
"""Chapter 6: a standalone MCP server (stdio) that lets any MCP client ask the watchtower what agents are doing.

Read-only, like the dashboard: two tools, no tool that changes anything. Needs the MCP Python SDK (`pip install mcp`,
checked with mcp 2.3.0); the watchtower package itself is stdlib only.

    claude mcp add watchtower -- python3 /path/to/code/mcp_server/watchtower_mcp.py     # Claude Code
    # Agent SDK: ClaudeAgentOptions(mcp_servers={"watchtower": {"command": "python3", "args": [".../watchtower_mcp.py"]}})

Paths come from the environment: AGENT_EVENTS_LOG (hook log) and CLAUDE_PROJECTS_DIR (transcripts).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # so `watchtower` imports from code/

from mcp.server import MCPServer  # noqa: E402

from watchtower.projector import live_map  # noqa: E402
from watchtower.transcripts import scan_all  # noqa: E402

LOG = Path(os.environ.get("AGENT_EVENTS_LOG", Path.home() / ".agent-events.jsonl"))
PROJECTS = Path(os.environ.get("CLAUDE_PROJECTS_DIR", Path.home() / ".claude" / "projects"))

mcp = MCPServer("watchtower")


@mcp.tool()
def sessions(limit: int = 10) -> list[dict]:
    """Agent sessions seen by the observer hook, most recent first: state (running, waiting, idle, ended),
    a stuck flag, tool counts and subagents. Use it to answer "what are my agents doing?"."""
    limit = max(1, min(limit, 50))
    return [{k: s[k] for k in ("session_id", "state", "stuck", "cwd", "tool_calls", "last_tool", "subagents")}
            for s in live_map(LOG)[:limit]]


@mcp.tool()
def token_usage(limit: int = 10) -> list[dict]:
    """Tokens per Claude Code session from local transcripts: messages, tokens read (fresh + cache), output tokens,
    cache hit rate and number of subagents. Use it to answer "which session cost the most?"."""
    limit = max(1, min(limit, 50))
    rows = []
    if PROJECTS.is_dir():
        for project, items in scan_all(PROJECTS).items():
            for s in items:
                t = s.total
                rows.append({"project": project, "session_id": s.session_id, "messages": t.messages,
                             "tokens_read": t.total_input, "output_tokens": t.output_tokens,
                             "cache_hit_rate": round(t.cache_hit_rate, 3), "subagents": len(s.subagents)})
    return sorted(rows, key=lambda r: r["tokens_read"], reverse=True)[:limit]


if __name__ == "__main__":
    mcp.run()          # stdio: the client starts this process and talks over stdin/stdout
