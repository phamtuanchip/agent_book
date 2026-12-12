# 16. Practice project: ai-orchestration, an agent dashboard you build yourself

**Status:** Outline · **Goal:** learn how Claude agents really work by building the instrument panel that watches them.

> **In the car.** The fastest way to understand a car is to build its instrument panel: you have to learn what every
> sensor reports, when the engine idles, where the fuel goes. Here you build the panel (and later a small dispatch
> desk) for your own Claude agents. Lab 1 starts from [`code/hooks/observe.py`](../../code/hooks/observe.py); Lab 11 is
> the platform of [Chapter 19](19-build-a-minimal-platform.md).

## Why this project
Reading the docs explains agents; building a monitor for them shows how they behave: when a session waits for you,
how subagents start and stop, where the tokens go, what hooks and transcripts contain, and how fragile delegated work
can be. **ai-orchestration** is a small Python (stdlib) web app plus a PWA that does exactly that. Each stage below is a
lab that maps to a chapter of this book.

## Labs

| Lab | Build | You learn (chapter) |
|---|---|---|
| 1 | An observer hook that writes `session id + agent id + event + time` to a local log | Hooks, lifecycle events, zero-token observability (8) |
| 2 | Read the session transcripts → token usage per session and per subagent | The agent loop and its cost (1, 10) |
| 3 | A projector → a **Live Map**: sessions with state (running / waiting for you / idle) and their subagents | Agent types, fork vs fresh, subagent lifecycles (3, 4) |
| 4 | History + SQLite store, with tests | Sessions, persistence, reliability (11, 12) |
| 5 | Alerts and a System page (host health from journald) | Observability, what deserves an alert (9) |
| 6 | Put it online behind an identity proxy (JWT checked at the origin), as a PWA for mobile | Guardrails at the environment layer (7) |
| 7 | Compare with the official views: Agent view, `/usage`, Remote Control, OpenTelemetry | What Claude already offers (9, 13) |
| 8 | Fix nested agents: draw parent → child → grandchild using OTel `parent_agent_id` (or `claude agents --json`), with depth-3 tests | Multi-agent trees (4, 9) |
| 9 | Admin tab: a web terminal with full privileges, plus warning → log shortcut → fix | Security design for powerful tools (7, 15) |
| 10 | Front-end plugins: install/uninstall tabs, sandboxed in iframes | Extensibility and isolation (6, 7) |
| 11 | An **agent runner** on the Claude Agent SDK: start, budget and stop agents from the dashboard | Harness vs orchestrator, the SDK in practice (2, 4, 10) |

## Principles to keep while building
- The dashboard observes; it does not run agents (until Lab 11, as a separate service).
- Read-only by default; anything that acts gets its own process, authentication, kill switch and audit.
- Small commits; every lab ends with tests.
- Use agents to build it, and watch them in the dashboard as you go: the project observes its own construction.

## To write
- Starter code and tests for Labs 1-3.
- Screenshots of the Live Map at each stage.
