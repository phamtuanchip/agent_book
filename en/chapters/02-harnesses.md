# 2. Harnesses: four ways to run the loop

**Status:** Draft · **Goal:** the reader picks the right harness for a project, and runs a first Agent SDK agent.

> **In the car.** The model is the driver; the **harness** is the engine, gearbox, brakes and controls that turn the
> driver's decisions into motion. The manufacturer (Anthropic) sells this at four levels of completeness: an engine on
> its own, an engine with a gearbox, a complete rolling chassis you put your own body on, and a leasing service where
> they own and run the car for you. Claude Code is their finished car.

## What a harness does

A **harness** (Vietnamese: *khung chạy agent*) is the program wrapped around the model. It:

- builds the context and sends it to the model;
- executes the tools the model asks for, after permission checks;
- manages the context when it gets long (caching, compaction);
- spawns subagents, fires hooks, saves and resumes sessions;
- enforces limits: turns, budget, time.

Claude Code is a harness with a terminal interface. The loop you wrote in Chapter 1 is a tiny harness.

## The four options

| # | Option | You write | Who hosts | In the car | Use when |
|---|---|---|---|---|---|
| 1 | **Messages API**, manual loop (`anthropic` SDK) | The loop and every tool | You | Engine only | Full control: custom approval, logging or conditional execution |
| 2 | **Tool Runner** (`client.beta.messages.tool_runner`, beta) | Only the tool functions | You | Engine + gearbox | Your own tools, without writing the loop |
| 3 | **Claude Agent SDK** (`claude-agent-sdk` / `@anthropic-ai/claude-agent-sdk`) | A prompt + options | You | Rolling chassis | Claude Code's full harness inside your own program or service |
| 4 | **Managed Agents** (beta, REST + SDKs) | An agent config + your tool results | Anthropic (loop + sandbox) | Leasing with chauffeur | Nothing to host; stored, versioned agents; long-running sessions; schedules |

Sources: [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview),
[Managed Agents overview](https://platform.claude.com/docs/en/managed-agents/overview),
[tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview).

**The Tool Runner is not the Agent SDK.** The Tool Runner is a thin helper in the normal API SDK: it loops over tools
*you* define and has no built-in tools, no filesystem and no sandbox. The Agent SDK is Claude Code as a library, with
built-in tools, permissions, sessions, hooks, subagents and MCP. Both are *harness only*: you host them.

## A decision tree

```text
Do you want to run any servers or containers for the agent?
├─ No  → Managed Agents (beta). Check data-retention needs first: it is stateful and,
│        as of this writing, not eligible for Zero Data Retention or HIPAA coverage.
└─ Yes → Does the agent need files, a shell, code search or the web?
         ├─ Yes → Claude Agent SDK
         └─ No  → Do you need to step in between turns (approval, custom logging, branching)?
                  ├─ Yes → Messages API manual loop
                  └─ No  → Tool Runner
```

For an **agent platform** (Chapters 18-19) the usual answer is the Agent SDK for the workshop bays, with your own
dispatcher, policy and ledger around it, and Managed Agents as a second "bay type" when you do not want to host
sandboxes.

## The Claude Agent SDK

From the official overview: the Agent SDK gives you "the same tools, agent loop, and context management that power
Claude Code, programmable in Python and TypeScript". It runs the Claude Code binary as a subprocess that owns a shell,
a working directory and session files ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).

What it brings ([overview](https://code.claude.com/docs/en/agent-sdk/overview),
[agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)):

| Capability | What it is |
|---|---|
| Built-in tools | `Read`, `Edit`, `Write`, `Glob`, `Grep`, `Bash`, `WebSearch`, `WebFetch`, `ToolSearch`, `Agent`, `Skill`, `AskUserQuestion`, task tools |
| Permissions | `allowed_tools`, `disallowed_tools`, `permission_mode`, a `can_use_tool` callback |
| Limits | `max_turns`, `max_budget_usd` (covers subagent spend), `effort` |
| Hooks | Python/TypeScript callbacks on `PreToolUse`, `PostToolUse`, `Stop`, `SubagentStart`/`SubagentStop`, `PreCompact` and more |
| Subagents | `agents={...}` with `AgentDefinition` |
| MCP | External MCP servers, or in-process tools with `@tool` + `create_sdk_mcp_server` |
| Sessions | Resume or fork by `session_id`; a `SessionStore` adapter to keep transcripts off the local disk |

### The message stream

`query(prompt=..., options=...)` yields messages as the loop runs:

- `SystemMessage` with subtype `init` (session metadata), `compact_boundary` after compaction, and others;
- `AssistantMessage`, one per content block (text or a tool call);
- `UserMessage`, carrying tool results back to the model;
- `ResultMessage` at the end, with `subtype` (`success`, `error_max_turns`, `error_max_budget_usd`,
  `error_during_execution`, …), `result`, `total_cost_usd`, `usage`, `num_turns` and `session_id`.

A single-shot `query()` **raises after yielding an error result**, so wrap the loop in `try` if your program must
continue.

### A first agent

[`code/examples/sdk_first_agent.py`](../../code/examples/sdk_first_agent.py), read-only, with limits:

```python
from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ResultMessage,
                              TextBlock, ToolUseBlock, query)

options = ClaudeAgentOptions(
    tools=["Read", "Glob", "Grep"],          # availability: the only built-ins the model sees
    allowed_tools=["Read", "Glob", "Grep"],  # permission: run them without asking
    permission_mode="dontAsk",               # anything else that would prompt is denied
    max_turns=15,                            # speed limiter
    max_budget_usd=0.50,                     # fuel cap for the whole trip
    effort="low",                            # a reading job needs little reasoning
)

async for message in query(prompt="Summarize what this repository is about", options=options):
    if isinstance(message, AssistantMessage):
        for block in message.content:
            if isinstance(block, ToolUseBlock):
                print(f"[tool] {block.name} {block.input}")
    elif isinstance(message, ResultMessage):
        print(message.subtype, message.result, message.total_cost_usd)
```

Two layers of control are easy to confuse ([custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)):

- **Availability** (`tools`): which tools the model can see at all.
- **Permission** (`allowed_tools`, `disallowed_tools`, `permission_mode`): which calls run without asking.

Listing a tool in `allowed_tools` does not remove the others; it only pre-approves. To make an agent truly read-only,
limit `tools` *and* choose a permission mode that denies anything that would prompt.

### Authentication, licence and branding

- Use API-key authentication (or a cloud provider's) for anything you build on the SDK. The overview states that,
  unless previously approved, Anthropic does not allow third-party developers to offer claude.ai login or rate limits
  for their products ([overview](https://code.claude.com/docs/en/agent-sdk/overview)).
- Use is governed by Anthropic's Commercial Terms of Service.
- Branding: your product may say "Powered by Claude" but must not present itself as Claude Code.

In the car: a dealer may say "with a Claude engine"; it may not paint the manufacturer's logo on its own car.

## Managed Agents in one paragraph

Managed Agents (beta header `managed-agents-2026-04-01`) is built around four objects: an **agent** (model, system
prompt, tools, MCP servers, skills), an **environment** (where sessions run: an Anthropic-managed cloud sandbox or a
self-hosted sandbox), a **session** (a running instance doing one task) and **events** (messages between your
application and the agent, streamed over server-sent events). Agents are created once and referenced by ID; sessions
keep their history server-side until you delete them
([overview](https://platform.claude.com/docs/en/managed-agents/overview)). In the car: you register the vehicle spec
with the leasing company once, then book trips by phone.

## Pitfalls

- **Picking the chassis for a moped.** A one-shot classification does not need the Agent SDK.
- **Confusing availability and permission** (above). Test that a forbidden tool is really refused.
- **Forgetting the SDK is stateful.** Sessions, working files and transcripts live on the local disk of the process
  that ran them, unless you add a `SessionStore` and storage for working files (Chapter 11).
- **Building on a claude.ai subscription login.** Use API credentials for products.

## To write
- The same task in all four harnesses, side by side, with token counts.
- A Managed Agents quickstart in Python, copied from the official quickstart.
