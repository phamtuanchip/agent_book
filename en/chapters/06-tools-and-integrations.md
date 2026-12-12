# 6. Tools and integrations: built-in tools, MCP, skills, plugins

**Status:** Draft · **Goal:** the reader gives each agent exactly the tools it needs, and no more, and knows when to
build an MCP server, a custom tool or a skill.

> **In the car.** Tools are the controls and accessories: steering, pedals, wipers, GPS, a trailer hitch. A delivery
> van needs a hitch; a school bus does not. **MCP** is the standard socket: any accessory built to the standard plugs
> into any car that has the socket, whoever made either. A **plugin** is an accessory kit from the catalogue: the
> parts, the mounting and the manual in one box.

## Kinds of tools

| Kind | Who runs it | Examples |
|---|---|---|
| **Built-in harness tools** | The harness, on your machine or sandbox | `Read`, `Edit`, `Write`, `Glob`, `Grep`, `Bash`, `WebSearch`, `WebFetch`, `Agent`, `Skill` ([agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)) |
| **Custom tools** | Your code | A function that looks up an order, an in-process SDK MCP tool |
| **MCP tools** | An MCP server (local process or remote URL) | GitHub, a database, a ticket system |
| **Server tools** (Messages API) | Anthropic's infrastructure | Web search, web fetch, code execution ([tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)) |

## MCP: the standard socket

The **Model Context Protocol** is an open standard, introduced by Anthropic in 2024, for connecting models to tools and
data ([announcement](https://www.anthropic.com/news/model-context-protocol),
[specification](https://modelcontextprotocol.io/specification/2025-06-18)). An MCP server exposes tools (and resources
and prompts); any MCP client, Claude Code, the Agent SDK, Managed Agents or another vendor's agent, can use them.

Why it matters for a platform: tools behind MCP are **portable**. You write the "orders" integration once and every
harness, Claude's or another vendor's (Chapter 17), can plug it in. That is one of the pillars of an independent
platform (Chapter 18).

Tool names from MCP servers follow `mcp__<server>__<tool>` in Claude Code and the SDK, which is how you allow or deny
them ([SDK MCP](https://code.claude.com/docs/en/agent-sdk/mcp)).

## A custom tool in the Agent SDK

The SDK hosts small tools **in-process** as an MCP server, so you do not need a separate program
([custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)):

```python
from typing import Any
from claude_agent_sdk import ClaudeAgentOptions, ToolAnnotations, create_sdk_mcp_server, query, tool

ORDERS = {"A-1001": "shipped", "A-1002": "packing"}   # stand-in for your database

@tool(
    "order_status",
    "Look up the status of one order by its id, e.g. A-1001.",
    {"order_id": str},
    annotations=ToolAnnotations(readOnlyHint=True),   # read-only: may run in parallel
)
async def order_status(args: dict[str, Any]) -> dict[str, Any]:
    status = ORDERS.get(args["order_id"])
    if status is None:
        return {"content": [{"type": "text", "text": f"No order {args['order_id']}."}], "is_error": True}
    return {"content": [{"type": "text", "text": f"{args['order_id']}: {status}"}]}

shop = create_sdk_mcp_server(name="shop", version="1.0.0", tools=[order_status])

options = ClaudeAgentOptions(
    mcp_servers={"shop": shop},
    tools=[],                                   # no built-in tools at all
    allowed_tools=["mcp__shop__order_status"],  # pre-approve only this one
)
# async for message in query(prompt="Where is order A-1002?", options=options): ...
```

Things the docs point out:

- A handler error does not stop the loop; return `is_error: True` with a message the model can act on.
- Annotations (`readOnlyHint`, `destructiveHint`, …) are **hints, not enforcement**. Keep them truthful.
- Tool search is on by default for SDK MCP tools: the model sees names and loads full schemas on demand, which keeps the
  context small when you have many tools.

## Writing tools the model uses well

From Anthropic's [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents):

- **Fewer, higher-level tools.** `schedule_meeting` beats `list_users` + `list_events` + `create_event` when that is
  the task.
- **Clear names and descriptions**, written for a new colleague: what it does, when to use it, what the parameters
  mean, an example value.
- **Meaningful outputs**: names instead of opaque IDs, a `concise`/`detailed` option, pagination and truncation with a
  note saying so.
- **Helpful errors**: "No order A-1009. Order ids look like A-1001." beats `KeyError`.
- **Evaluate tools with real tasks** and read the transcripts to see where the model gets confused (Chapter 12).

## Skills, agents, commands, plugins

| | What it is | Lives in | In the car |
|---|---|---|---|
| **Skill** | Knowledge and steps loaded into the **current** agent when relevant | `.claude/skills/<name>/SKILL.md` | A manual from the glovebox |
| **Agent** | A **separate worker** with its own context, tools and model | `.claude/agents/<name>.md` | A second car |
| **Command** | A shortcut the user types (`/review`) | `.claude/commands/` or a skill | A button on the dashboard |
| **Plugin** | A bundle of skills, agents, commands, hooks and MCP servers, installable from a marketplace ([plugins](https://code.claude.com/docs/en/plugins/overview)) | A plugin repo | An accessory kit |

Choosing between them:

- The model needs **know-how** (how we write migrations) → a skill.
- The job needs **isolation** (separate context, fewer tools, another model) → an agent.
- The model needs to **reach a system** (database, ticket tracker) → an MCP server or a custom tool.
- You want to **ship all of it to a team** → a plugin.

## MCP server or skill?

| Question | MCP server | Skill |
|---|---|---|
| Does it call an external system with credentials? | Yes: keep the credentials in the server | No |
| Must it work in other vendors' agents too? | Yes, MCP is a standard | Partly: the Agent Skills format is published, but support varies |
| Is it mostly instructions and small scripts? | Overkill | Yes |
| Does it need strict input validation and audit? | Yes, code with a schema | Scripts can, but less naturally |

## Least privilege per role

| Role | Tools | Not |
|---|---|---|
| Researcher / reader | `Read`, `Glob`, `Grep`, `WebSearch`, `WebFetch` | `Edit`, `Write`, `Bash` |
| Reviewer | `Read`, `Glob`, `Grep` | anything that writes |
| Test runner | `Bash` limited to test commands (`Bash(npm test *)`), `Read`, `Grep` | `Edit`, `Write` |
| Coder | `Read`, `Glob`, `Grep`, `Edit`, `Write`, `Bash` in a sandbox | deploy tools, production credentials |
| Customer-facing assistant | Your MCP tools only (`tools=[]` for built-ins) | shell, files |

Each extra tool is extra context, extra choice for the model, and extra attack surface (Chapter 7).

## Pitfalls

- **Giving every agent every tool** because it is easier.
- **Thin wrappers around raw APIs**, which force the model to make ten calls and juggle IDs.
- **Secrets in tool arguments or prompts.** Keep them inside the MCP server or behind a credential-injecting proxy.
- **Trusting tool output.** Text returned by a tool (a web page, a ticket) can carry injected instructions (Chapter 7).

## To write
- A standalone MCP server example (stdio) with tests, and the same server used from Claude Code and the SDK.
- Tool search with a large tool set: measured context before and after.
