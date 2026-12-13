# Claude Agent Development (English edition)

> The book is written in Vietnamese first: see the [Vietnamese edition](../README.md). This English edition
> follows it and may lag behind.

A practical book on AI agents for readers who start from zero: what an agent is, how to build, run, observe and
govern one with Claude (Claude Code, the Claude Agent SDK, the Messages API and Managed Agents), and finally how to
design and build **your own independent agent platform**.

> **Status:** first full draft (2026-12-12). Product facts come from the official docs as of that date; several
> features are in beta or research preview, so check every fact against the live docs before relying on it (see
> [Sources](chapters/appendix-b-sources.md)). The code in [`code/`](../code/README.md) runs and has offline tests.

![High-level design](../assets/agent-architecture-en.png)

## The one-paragraph version

An agent is a loop: a model reads the context, asks for tool calls, a **harness** runs them and feeds the results back,
until the job is done. The book explains it with a car. The model is the **driver**; the harness is the **engine and
drivetrain**; tools are the **controls**; tokens are **fuel**; **guardrails** are the brakes and the fences; hooks are
the **sensors**; a dashboard is the **instrument panel**; an orchestrator is the **fleet dispatcher**. Anthropic is the
**manufacturer** that sells engines (the API), a rolling chassis (the Agent SDK), a leasing service (Managed Agents) and
its own car (Claude Code). An agent platform is the **dealership** that serves customers on top of all that; an
independent one is a **multi-brand dealer**. [Chapter 0](chapters/00-start-here-the-car.md) has the full map.

## Table of contents

| # | Chapter | Status |
|---|---|---|
| 0 | [Start here: an AI agent explained as a car](chapters/00-start-here-the-car.md) | Draft |
| | **Part I. The driver's seat: one agent** | |
| 1 | [What an agent is: the loop](chapters/01-the-agent-loop.md) | Draft |
| 2 | [Harnesses: four ways to run the loop](chapters/02-harnesses.md) | Draft |
| 3 | [Defining agents: types, fork vs fresh, where they run](chapters/03-defining-agents.md) | Draft |
| 4 | [Multi-agent systems: subagents, orchestrators and patterns](chapters/04-multi-agent.md) | Draft |
| 5 | [Context engineering](chapters/05-context-engineering.md) | Draft |
| 6 | [Tools and integrations: built-in tools, MCP, skills, plugins](chapters/06-tools-and-integrations.md) | Draft |
| | **Part II. Brakes, instruments and maintenance** | |
| 7 | [Guardrails and security](chapters/07-guardrails-and-security.md) | Draft |
| 8 | [Hooks](chapters/08-hooks.md) | Draft |
| 9 | [Observability and dashboards](chapters/09-observability.md) | Draft |
| 10 | [Cost control](chapters/10-cost-control.md) | Draft |
| 11 | [Reliability and recovery](chapters/11-reliability.md) | Draft |
| 12 | [Evals and testing agents](chapters/12-evals-and-testing.md) | Draft |
| | **Part III. The fleet and the dealership: platforms** | |
| 13 | [Running agents unattended: background, worktrees, cloud, schedules](chapters/13-unattended-agents.md) | Draft |
| 14 | [Human in the loop and governance](chapters/14-human-in-the-loop-and-governance.md) | Draft |
| 18 | [Designing an independent agent platform](chapters/18-agent-platform-architecture.md) | Draft |
| 19 | [Build it: a minimal agent platform on the Claude Agent SDK](chapters/19-build-a-minimal-platform.md) | Draft |
| | **Part IV. Practice and the wider market** | |
| 15 | [Case study: a web admin console built by agents](chapters/15-case-study-admin-console.md) | Draft |
| 16 | [Practice project: ai-orchestration, an agent dashboard you build yourself](chapters/16-practice-project-ai-orchestration.md) | Draft |
| 17 | [Comparing agent ecosystems: Claude, OpenAI, GitHub Copilot, Google](chapters/17-ecosystem-comparison.md) | Draft |
| 20 | [The Claude ecosystem map: from the engine to the car in the showroom](chapters/20-claude-ecosystem-map.md) | Draft |
| A | [Glossary (English / Vietnamese / car)](chapters/appendix-a-glossary.md) | Draft |
| B | [Sources and further reading](chapters/appendix-b-sources.md) | Draft |

Chapters 18 and 19 keep their numbers so that links stay stable; read them after 14.

## Reading paths

- **New to AI agents:** 0 → 1 → 2 → 3 → 6 → 7, run the examples in [`code/`](../code/README.md), then continue in order.
- **Already using Claude Code:** skim 0-3, read 5-12, then 18-19.
- **Planning a platform:** 0, 2, 7, 9, 14, 18, 19, and 17 for vendor choices.

## Guide for writers

- One chapter per file. Keep the header block (status, goal, reader outcome) and the "To write" list; remove an item
  once it is covered.
- Open with an "In the car" box that uses the map in Chapter 0 (driver, dealership, manufacturer), then show one real
  example (a config, a command, a short code sample), then list pitfalls.
- Runnable code lives in `code/` with offline tests (`python -m unittest discover -s code/tests`); chapters quote it.
- Every product fact gets a link to the official docs in Appendix B. Mark beta and research-preview features as such.
- No secrets, internal hostnames, private repos or company data in examples. Use neutral names (`my-dashboard`,
  `example.com`).
- Code samples must run. Never guess SDK names: copy them from the official docs.
- Language: English. The glossary keeps the Vietnamese terms.
