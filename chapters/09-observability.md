# 9. Observability and dashboards

**Status:** Draft · **Goal:** the reader knows what Claude shows out of the box and when to build a monitor.

## What Anthropic offers (from the docs, 2026-12-12)

| Option | Live per-session state | Per-subagent state | Tokens/cost |
|---|---|---|---|
| Agent view `claude agents` (research preview, terminal; `--json` available) | Yes: Working / Needs input / Idle / Completed / Failed | No (flat list) | Via `/usage` |
| Status line, `/usage` | Current session | No | Current session + local 24h/7d |
| Remote Control, Claude Code on the web (phone/web) | Yes, per session | Subagent progress synced | Per plan |
| OpenTelemetry export | No (counters + events) | Rebuildable: events carry `agent_id`, `parent_agent_id` | Yes, near real time |
| Team/Enterprise analytics, Console, Analytics APIs | No | No (beta API groups by agent/session) | Aggregate, delayed |
| Managed Agents session viewer | Yes | Yes (threads) | Yes |
| Agent SDK | If you build it | Via hooks/messages | Yes |

No official single dashboard shows a live, multi-session, multi-host session → subagent tree on web and mobile.

## Building your own monitor (the "instrument panel")
- It is not a harness: it only reads hooks and transcripts. No model calls, no tokens, read-only.
- Example architecture: an observer hook → an event log / SQLite → a projector → a live tree, history and alerts,
  served behind an identity proxy.
- A common gap: nested subagents shown flat. Fix it with `parent_agent_id` from OpenTelemetry events, or with
  `claude agents --json`.
- Rebuild it on the Agent SDK only when it must *start and control* agents: then add a separate agent-runner service
  with its own guardrails, and keep the dashboard as its UI.

## To write
- An OpenTelemetry setup example (env vars, a local collector) from the docs.
- Alert design: what deserves a notification.
