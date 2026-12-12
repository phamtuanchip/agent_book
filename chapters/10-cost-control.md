# 10. Cost control

**Status:** Draft · **Goal:** the reader can measure cost per finished task, and knows which levers reduce it without
losing quality.

> **In the car.** Fuel cost depends on the engine you choose, how hard you drive, how much load you carry, and how many
> cars you send. Season passes make daily routes cheaper. A fuel card with a limit stops a runaway trip. The only number
> that matters at the end is the cost per delivery made, not the price per litre.

## Where the money goes

- **Tokens** dominate. Every turn bills the full input (context) plus the output; input usually dominates (Chapter 1).
  The SDK hosting guide notes that token cost typically exceeds container cost by an order of magnitude or more
  ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).
- **Infrastructure**: containers, storage, the observability stack.
- **Managed Agents** bill session runtime on top of tokens (beta; check current
  [pricing](https://platform.claude.com/docs/en/about-claude/pricing)).

## Measure first

| Where | What you get |
|---|---|
| Agent SDK `ResultMessage` | `total_cost_usd`, `usage` (main loop), `model_usage` (whole tree, per model) ([cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking)) |
| Messages API responses | `usage.input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens` |
| Claude Code | `/usage`, the status line ([costs](https://code.claude.com/docs/en/costs)) |
| OpenTelemetry | Cost and token metrics, near real time ([monitoring](https://code.claude.com/docs/en/monitoring-usage)) |
| Organisation level | Console, Usage and Cost Analytics API |

Then compute **cost per completed task**: total spend ÷ tasks that met the acceptance bar. A cheap run that fails and
is retried twice is not cheap.

## The levers, in order

Free wins first, trade-offs after:

| # | Lever | Effect | Trade-off |
|---|---|---|---|
| 1 | **Prompt caching** (stable prefix) | Repeated input billed at a fraction | None, if the prefix is stable (Chapter 5) |
| 2 | **Read less** | Smaller context every later turn: `grep` before `read`, `head`/`tail` logs | Agent may miss something; give it a way to read more |
| 3 | **Fewer, better tools** | Smaller fixed prefix, fewer wasted calls | Tool design work (Chapter 6) |
| 4 | **Limits**: `max_turns`, `max_budget_usd`, task budgets | Caps runaway runs | A capped run ends unfinished: handle it |
| 5 | **Effort** (`low` … `max`) | Lower effort = fewer, shorter reasoning steps | Quality on hard tasks |
| 6 | **Model per role** | A smaller model for reading-heavy workers | Quality; also caches are per model |
| 7 | **Delegate reading** to subagents | Parent context stays small | Each subagent pays its own prefix (Chapter 4) |
| 8 | **Batch** non-urgent work (Message Batches API) | Lower price, results later | Not interactive |

Two notes from the official guidance: try the stronger model at a **lower effort** before building a cascade of
models, because one model keeps one cache; and tune effort **per route**, measured on real tasks, rather than globally.

## A before/after example

A nightly "summarize yesterday's CI failures" agent, measured on 20 nights (illustrative):

| | Before | After |
|---|---|---|
| What it read | Full CI logs (≈ 40,000 tokens each) | `grep -B5 -A20 FAILED` excerpts (≈ 3,000) |
| Effort | default | `low` |
| Turns per run | 18 | 7 |
| Input tokens per run | ≈ 600,000 | ≈ 60,000 |
| Quality (human rating, 1-5) | 4.1 | 4.0 |

The win came from **reading less**, not from a cheaper model. Measure quality alongside cost (Chapter 12), or you will
"save" money by producing worse work.

## Budgets on a platform

A platform needs budgets at three levels:

| Level | Mechanism | In [`code/garage`](https://github.com/phamtuanchip/agent_book/tree/main/code/garage) |
|---|---|---|
| Per run | `max_budget_usd`, `max_turns` from the agent spec | `AgentSpec.max_budget_usd` → SDK options |
| Per tenant | Refuse new jobs whose worst case would exceed what is left | `Dispatcher.submit` raises `BudgetExceeded` |
| Global | Concurrency limit, rate limits, a daily cap | `Dispatcher(max_concurrency=…)` |

The SDK's budget check happens after each model response, so spend can pass the cap by up to one response (plus any
running subagents): leave headroom ([agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).

## The cost of delegation and forks

- Each subagent pays for its own system prompt, tool definitions and reads. Ten workers that each read the same
  20,000-token file cost ten times that file.
- A fork re-sends the whole parent history on every one of its turns (Chapter 3).
- Wide fan-outs also hit rate limits; batch them.

## Pitfalls

- **Optimizing price per token instead of cost per task.**
- **No cap** on an unattended agent.
- **Cache breakers** that silently multiply the bill (a timestamp in the system prompt).
- **Changing three levers at once**, so you cannot tell which one helped or hurt.

## To write
- A cost dashboard panel: cost per task by agent type, per day.
- Measured numbers for the before/after example from a real run.
