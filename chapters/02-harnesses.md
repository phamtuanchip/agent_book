# 2. Harnesses: four ways to run the loop

**Status:** Draft · **Goal:** the reader picks the right harness for a project.

A **harness** (Vietnamese: *khung chạy agent*) is the program wrapped around the model. It sends the context, executes
tools, checks permissions, manages the context when it gets long, spawns subagents, fires hooks and saves sessions.
Claude Code is a harness.

| # | Option | You write | Who hosts | Use when |
|---|---|---|---|---|
| 1 | Messages API, manual loop (`anthropic` SDK) | The loop and every tool | You | Full control: custom approval or logging |
| 2 | Tool Runner (`client.beta.messages.tool_runner`) | Only the tool functions | You | Your own tools, without writing the loop |
| 3 | **Claude Agent SDK** (`claude-agent-sdk` / `@anthropic-ai/claude-agent-sdk`) | A prompt + options | You | Claude Code's full harness inside your own program |
| 4 | Managed Agents (beta, REST) | An agent config + your tool results | Anthropic (loop + sandbox) | Nothing to host; stored, versioned agents; schedules; multi-agent |

The Tool Runner is not the Agent SDK. The Tool Runner is a thin helper in the normal API SDK. The Agent SDK is Claude
Code as a library.

## The Claude Agent SDK
- `query(prompt, options)` runs the same loop as the CLI, with the built-in tools (Read / Write / Edit / Bash / Glob /
  Grep / WebSearch / WebFetch), context management, subagents, hooks, MCP, permissions and sessions.
- Its message stream yields init/system messages, assistant and user messages, and a final result with cost and usage
  for the whole agent tree. Budget caps (`max_turns`, `max_budget_usd`) cover subagent spend.
- Uses: embedding an agent in a product or automation (a CI fixer, a ticket triager, a per-PR agent, an orchestrator).
- Harness only: you host it and provide credentials. Check its authentication and billing model, which may differ from
  a Claude Code subscription.

## To write
- A minimal SDK example (read-only tools, prints the result and usage), copied from the official docs.
- A decision tree from these four options.
