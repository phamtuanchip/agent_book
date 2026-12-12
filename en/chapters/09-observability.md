# 9. Observability and dashboards

**Status:** Draft · **Goal:** the reader knows what Claude shows out of the box, what to record, and when to build a
monitor of their own.

> **In the car.** The instrument panel (*đồng hồ taplo*) shows speed, fuel and warning lights for one car; the dashcam
> records the trip; a fleet operator adds GPS tracking for every car on one map. None of them drive. An agent
> dashboard is the same: it **reads** what agents do, it never acts for them.

## Three kinds of signal

| Signal | Question | Agent source | In the car |
|---|---|---|---|
| **State** | What is running right now, and does it need me? | Hooks, the SDK message stream, Agent view | Warning lights, "door open" |
| **Events and traces** | What happened, in what order, which agent did it? | Hooks, OpenTelemetry events and traces, transcripts | Dashcam and trip log |
| **Metrics** | How much, how often, how long? | OpenTelemetry metrics, `ResultMessage.total_cost_usd`, analytics APIs | Fuel gauge, odometer |

## Is OpenTelemetry the dashboard, or the orchestrator?

Neither. Three things are often confused:

| Thing | Role | In the car |
|---|---|---|
| **OpenTelemetry (OTel)** | An **open standard** for emitting and shipping metrics, events and traces from a program to any backend. No screen, no decisions | The **OBD-II port and signal wiring**: every car exports data in one format, any reader plugs in |
| **Dashboard** (Grafana, Datadog, the monitor in Chapter 16) | **Shows** what OTel and hooks send; read-only | The **instrument panel** and the fleet map |
| **AI orchestrator** (the dispatcher of Chapters 4, 18, 19) | **Decides**: assigns, runs, stops, retries jobs, enforces budgets | The **fleet dispatcher** |

A good platform uses all three, kept apart: the dispatcher runs agents; agents and dispatcher emit signals through OTel
(and hooks); the dashboard reads them. Because OTel is a standard, changing the agent vendor or the dashboard tool
needs no rewiring.

## What Anthropic offers (from the docs, 2026-12-12)

| Option | Live per-session state | Per-subagent state | Tokens/cost |
|---|---|---|---|
| Agent view `claude agents` (research preview, terminal; `--json` available) | Yes: Working / Needs input / Idle / Completed / Failed | No (flat list) | Via `/usage` |
| Status line, `/usage` | Current session | No | Current session + local 24h/7d |
| Remote Control, Claude Code on the web (phone/web) | Yes, per session | Subagent progress synced | Per plan |
| OpenTelemetry export ([monitoring](https://code.claude.com/docs/en/monitoring-usage)) | No (counters + events) | Rebuildable: events carry `agent_id`, `parent_agent_id` | Yes, near real time |
| Team/Enterprise analytics, Console, Analytics APIs | No | No (beta API groups by agent/session) | Aggregate, delayed |
| Managed Agents session viewer ([session observability](https://platform.claude.com/docs/en/managed-agents/session-observability)) | Yes | Yes (threads) | Yes |
| Agent SDK ([observability](https://code.claude.com/docs/en/agent-sdk/observability)) | If you build it | Via hooks/messages | Yes |

No official single dashboard shows a live, multi-session, multi-host session → subagent tree on web and mobile. A
platform that runs agents for many users needs its own instrument panel (Chapters 18-19).

## OpenTelemetry for SDK agents

The SDK inherits OpenTelemetry settings from the environment. From the
[hosting guide](https://code.claude.com/docs/en/agent-sdk/hosting) (traces need the enhanced-telemetry beta flag):

```bash
CLAUDE_CODE_ENABLE_TELEMETRY=1
CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1      # only needed for traces
OTEL_TRACES_EXPORTER=otlp
OTEL_METRICS_EXPORTER=otlp
OTEL_LOGS_EXPORTER=otlp
OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
OTEL_EXPORTER_OTLP_ENDPOINT=http://collector.example.com:4318
```

Prompt text and tool inputs are **not** exported by default; opt-in flags exist, and you should think twice before
using them. Send the data to any OpenTelemetry collector; because OTel is an open standard, the same pipeline can take
data from other vendors' agents (Chapter 17).

## What to record per agent run

A minimal event schema that works for one laptop and for a platform:

| Field | Example | Why |
|---|---|---|
| `ts` | `1765540000.123` | Ordering |
| `tenant`, `job_id` | `acme`, `9f2c…` | Who and which trip (platform) |
| `session_id` | from the SDK | Resume, link to the transcript |
| `agent_id`, `parent_agent_id`, `agent_type` | `a7…`, `a1…`, `reviewer` | Rebuild the tree |
| `kind` | `job.started`, `tool.called`, `tool.blocked`, `job.finished` | What happened |
| `tool` | `Bash` | Which control was used |
| `cost_usd`, `turns`, `result` | `0.42`, `11`, `success` | Fuel and outcome |

Record **IDs and names, not content**, by default. Content (prompts, file text, command output) belongs in the
transcript, with stricter access. [`code/garage/ledger.py`](../../code/garage/ledger.py) stores exactly this kind of event
in SQLite.

In the SDK stream you get most of this for free: the `init` system message carries the session metadata; messages from
inside a subagent carry `parent_tool_use_id`; the `ResultMessage` carries `total_cost_usd`, `usage`, `model_usage`
(whole tree), `num_turns` and `session_id` ([agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).

## Building your own monitor (the instrument panel)

- It is **not a harness**: it reads hooks, stream events and transcripts. No model calls, no tokens, read-only.
- A simple architecture: observer hook or SDK stream → event log (JSONL or SQLite) → projector (current state per
  session/agent) → live tree, history, alerts → served behind an identity proxy.
- A common gap: nested subagents shown flat. Fix it with `parent_agent_id` from OpenTelemetry events, with
  `parent_tool_use_id` from the SDK stream, or with `claude agents --json`.
- Build it on the Agent SDK only when it must **start and control** agents too: then add a separate agent-runner
  service with its own guardrails (Chapter 19), and keep the dashboard as its UI.

## Alerts: what deserves a notification

A warning light that is always on is ignored. Alert on states that need a human, or on money:

| Alert | Rule | In the car |
|---|---|---|
| Needs input | A session waits for approval longer than N minutes | "Door open" chime |
| Stuck | Running, but no new events (or no commits) for N minutes | Engine idling in a car park |
| Over budget | Spend for a job or tenant crosses 80% of its cap | Fuel light |
| Failure spike | Failed jobs above X% in the last hour | Several cars breaking down at once |
| Policy hits | `tool.blocked` events, especially repeated ones | Someone keeps trying the locked door |
| Store errors | SDK `mirror_error` messages when transcripts cannot be saved | The dashcam stopped recording |

Do **not** alert on every finished job; put those in a daily summary.

## Pitfalls

- **Logging content by default**, then discovering the log holds secrets and customer data.
- **A monitor that can act**: one bug away from running commands. Keep it read-only.
- **No tree**: forty agents in a flat list tell you nothing about who started whom.
- **Cost only from the monthly invoice**: record cost per job from the result message.

## To write
- A local OpenTelemetry collector setup (docker compose) with a ready dashboard.
- Screenshots of a live tree from the practice project (Chapter 16).
