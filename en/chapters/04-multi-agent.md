# 4. Multi-agent systems: subagents, orchestrators and patterns

**Status:** Draft · **Goal:** the reader knows when delegation pays off, how to write a brief, and how to keep a tree of
agents under control.

> **In the car.** One driver can only be in one place. For a big job you send other cars on errands, and a dispatcher
> keeps track of who is where. Each extra car burns its own fuel, and a message passed by phone always loses detail. A
> good dispatcher sends cars only when the errand is worth the fuel, and gives each driver a clear note.

## Subagents

An agent can start another agent only if its harness gives it a "spawn" tool (in Claude Code and the Agent SDK the
`Agent` tool). Each subagent:

- has its **own context window** and its own token bill;
- returns only its **final message** to the parent, not its intermediate reads;
- can have a narrower tool list and a different model than the parent.

Trees can be several levels deep (parent → child → grandchild). The Agent SDK caps depth with
`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` (default 3), concurrency with `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`, and total
spend with `max_budget_usd`, which counts subagent spend
([SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)).

The official docs list four benefits: **context isolation**, **parallelism**, **specialized instructions** and **tool
restrictions**. The first is usually the reason: a subagent can read fifty files and hand back one page.

## Harness vs orchestrator

- The **harness** runs one agent's loop: one car's engine.
- An **orchestrator** (agent pool) runs many agents: dispatch, run in parallel or in sequence, collect, retry, stop,
  enforce budgets. That is the fleet dispatcher.

Three levels of orchestration:

| Level | Who decides the plan | Examples | In the car |
|---|---|---|---|
| Model-driven | The parent model, turn by turn | Subagents via the `Agent` tool | The lead driver phones for help |
| Script-driven | A script the harness runs outside the conversation | Claude Code [dynamic workflows](https://code.claude.com/docs/en/workflows); Managed Agents multi-agent workflows | A route plan printed for the whole convoy |
| Service-driven | Your own service | A job queue + workers on the Agent SDK (Chapter 19); Managed Agents sessions started by your backend | The taxi company's dispatch centre |

An agent **platform** always has the third level, because it must also handle users, tenants, budgets, audit and
retries across many independent requests.

## Patterns

Anthropic describes five composable patterns
([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)); the last two are the
multi-agent ones:

| Pattern | Shape | Use when |
|---|---|---|
| Prompt chaining | A → B → C, with checks between steps | The steps are known in advance |
| Routing | Classify, then send to a specialist | Inputs fall into clear categories |
| Parallelization | Several calls at once, then combine (sectioning or voting) | Independent sub-tasks, or several opinions |
| **Orchestrator-workers** | A lead splits the task and delegates pieces | The pieces are not known in advance |
| **Evaluator-optimizer** | One agent produces, another grades, loop | There is a clear quality bar |

In practice, four multi-agent shapes cover most needs:

- **Fan-out / fan-in.** "Review these 12 services": one worker per service, then merge.
- **Lead + specialists.** A lead plans; a researcher, a coder and a tester each get one part.
- **Independent verifier.** A second agent, with no stake in the first one's answer, checks it (tests, review).
- **Pipeline.** Spec → code → review → docs, each a separate agent with its own tools.

Anthropic's [multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) is a
detailed real example of lead + parallel workers, including what went wrong (too many agents for simple questions,
duplicated work, vague briefs).

## When NOT to delegate

Do it yourself when:

- the job is a handful of tool calls on known targets ("read these two files");
- the next step depends tightly on every detail of the previous one;
- the summary would lose exactly the detail you need;
- you cannot afford the extra tokens: every subagent pays for its own system prompt and reads.

In the car: you do not send a second car to fetch something from the boot of your own.

## How to write a brief

A fresh subagent knows only what you write. A good brief has five parts:

```text
GOAL      Find why test_login fails on CI but passes locally.
CONTEXT   CI runs Python 3.12 in a container; locally 3.11. The failure is a timeout in
          tests/test_auth.py::test_login after the dependency update in commit abc123.
RULED OUT Network: the test uses a local fake server. Flakiness: it fails 10/10 on CI.
SCOPE     Read-only. Do not change code. Look at tests/, auth/, and the CI config only.
REPORT    The root cause in 3 sentences, the evidence (file:line), and a proposed fix.
          If you are not sure, say what you would check next.
```

Two traps:

- A delegated agent tends to **confirm the hypothesis it is handed**. Ask it to test the hypothesis, and to say if it
  is wrong.
- Ask for **evidence** (paths, lines, command output) in the report, so the parent can check instead of trust.

## Keeping a tree under control

| Control | How |
|---|---|
| Depth | `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`; or give workers no `Agent` tool |
| Width | `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`; batch large fan-outs |
| Spend | `max_budget_usd` on the query (covers the tree); `maxTurns` per `AgentDefinition` |
| Tools | A minimal `tools` list per worker |
| Visibility | `SubagentStart` / `SubagentStop` hooks; `parent_tool_use_id` on stream messages (Chapter 9) |
| Durability | Workers commit and push (or save artifacts) in small steps (Chapter 11) |

## Pitfalls

- **Cost is the sum of every agent.** Depth and fan-out multiply it.
- **Summaries lose detail.** Ask for evidence, not conclusions.
- **Duplicate work.** Two workers with overlapping briefs do the same reads.
- **Lost work.** A delegated agent that stalls before saving loses everything (a real case in Chapter 11).
- **Rate limits.** Very wide fan-outs can hit API rate limits; break them into batches
  ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).

## To write
- A measured comparison: one agent vs lead + 3 workers on the same task (quality, time, tokens).
