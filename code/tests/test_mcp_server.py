"""Test for the stdio MCP server (Chapter 6): start it as a subprocess, list and call its tools. Needs `mcp`."""

import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

try:
    from mcp import Client, StdioServerParameters
except ImportError:  # the rest of the suite stays dependency-free
    Client = None

SERVER = Path(__file__).resolve().parents[1] / "mcp_server" / "watchtower_mcp.py"


@unittest.skipIf(Client is None, "pip install mcp to run this test")
class McpServerTest(unittest.TestCase):
    def test_tools_over_stdio(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "events.jsonl"
            log.write_text("\n".join(json.dumps(e) for e in [
                {"ts": 1, "session_id": "s1", "hook_event_name": "UserPromptSubmit"},
                {"ts": 2, "session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Read"},
            ]) + "\n")
            project = Path(tmp) / "projects" / "p1"
            project.mkdir(parents=True)
            (project / "s1.jsonl").write_text(json.dumps({"type": "assistant", "message": {
                "id": "m1", "usage": {"input_tokens": 10, "output_tokens": 3, "cache_read_input_tokens": 90}}}) + "\n")
            env = {**os.environ, "AGENT_EVENTS_LOG": str(log), "CLAUDE_PROJECTS_DIR": str(Path(tmp) / "projects")}
            params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=env)

            async def scenario():
                async with Client(params) as client:
                    tools = await client.list_tools()
                    names = sorted(t.name for t in tools.tools)
                    sessions = await client.call_tool("sessions", {"limit": 5})
                    usage = await client.call_tool("token_usage", {})
                    return names, sessions.structured_content, usage.structured_content

            names, sessions, usage = asyncio.run(scenario())
            self.assertEqual(names, ["sessions", "token_usage"])
            self.assertEqual(sessions["result"][0]["state"], "running")
            self.assertEqual(sessions["result"][0]["last_tool"], "Read")
            self.assertEqual(usage["result"][0]["tokens_read"], 100)
            self.assertEqual(usage["result"][0]["cache_hit_rate"], 0.9)


if __name__ == "__main__":
    unittest.main()
