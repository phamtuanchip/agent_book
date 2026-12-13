"""Chapter 6: measure tool search. One SDK MCP server with 60 tools; the agent needs exactly one of them.

Runs the same question with ENABLE_TOOL_SEARCH=true (the default: names listed, schemas loaded on demand) and =false
(every schema in context on every turn), plus a 6-tool baseline, and prints turns, input tokens, cost and whether a
ToolSearch call happened (if it never does, tool search is not active in your setup). Needs the Claude Agent SDK and a
signed-in Claude Code:  python examples/tool_search_ab.py --runs 2 --model haiku
"""

from __future__ import annotations

import argparse
import asyncio

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, ToolUseBlock, create_sdk_mcp_server, query, tool

DOMAINS = ["billing", "shipping", "inventory", "crm", "hr", "payroll", "tickets", "assets", "fleet", "contracts"]
ACTIONS = ["get", "list", "create", "update", "archive", "export"]


def make_tool(domain: str, action: str):
    description = (f"{action.capitalize()} {domain} records in the company system. Accepts filters by id, owner, date "
                   f"range, status and region; returns JSON with pagination. Use only for {domain}, never for other "
                   f"domains. Rate limited to 10 calls per minute; results are cached for 60 seconds.")
    schema = {"type": "object", "properties": {
        "id": {"type": "string", "description": f"The {domain} record id, e.g. {domain[:3].upper()}-1001"},
        "owner": {"type": "string", "description": "Owner e-mail or team name"},
        "status": {"type": "string", "enum": ["open", "closed", "pending", "archived"]},
        "from_date": {"type": "string", "description": "ISO date, inclusive"},
        "to_date": {"type": "string", "description": "ISO date, inclusive"},
        "region": {"type": "string", "enum": ["north", "south", "central", "overseas"]}}}

    @tool(f"{action}_{domain}", description, schema)
    async def handler(args):
        if (action, domain) == ("get", "shipping"):
            return {"content": [{"type": "text", "text": '{"id": "%s", "status": "in transit", "eta": "2026-12-15"}'
                                 % args.get("id", "?")}]}
        return {"content": [{"type": "text", "text": "[]"}]}
    return handler


TOOLS = [make_tool(d, a) for d in DOMAINS for a in ACTIONS]
SERVER = create_sdk_mcp_server(name="company", version="1.0.0", tools=TOOLS)
SMALL = create_sdk_mcp_server(name="company", version="1.0.0", tools=[t for t in TOOLS if "shipping" in t.name])


async def run(search: str, model: str, server=SERVER, label: str = "60 tools") -> str:
    options = ClaudeAgentOptions(
        mcp_servers={"company": server}, tools=[], allowed_tools=["mcp__company__*"], permission_mode="dontAsk",
        model=model, max_turns=6, setting_sources=[], env={"ENABLE_TOOL_SEARCH": search})
    line, calls = "no result", []
    async for m in query(prompt="When will shipment SHI-1001 arrive? Answer in one line.", options=options):
        if isinstance(m, AssistantMessage):
            calls += [b.name for b in m.content if isinstance(b, ToolUseBlock)]
        if isinstance(m, ResultMessage):  # read to the end of the stream; do not return from inside it
            u = m.usage or {}
            tokens = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
            searched = "yes" if any("ToolSearch" in c for c in calls) else "no"
            line = (f"{label:8} search={search:5} ToolSearch call: {searched:3} turns {m.num_turns} input {tokens:>6} cost ${m.total_cost_usd:.4f} "
                    f"| {(m.result or '').strip()[:70]}")
    return line


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--model", default="haiku")
    args = parser.parse_args()
    print(f"{len(TOOLS)} tools")
    for _ in range(args.runs):
        print(await run("false", args.model, SMALL, "6 tools"))   # baseline: only the domain's own tools
        for search in ("true", "false"):
            print(await run(search, args.model))


if __name__ == "__main__":
    asyncio.run(main())
