# Claude Agent Development

A practical book on building, running, observing and governing AI agents with Claude: Claude Code, the Claude Agent
SDK, the Messages API and Managed Agents.

> **Status:** outline + first drafts (2026-12-12). Chapters marked *Outline* still need to be written. Product facts
> come from the official docs as of 2026-12-12; several features are in beta or research preview, so check every fact
> against the live docs before publishing (see [Sources](chapters/appendix-b-sources.md)).

![High-level design](assets/agent-architecture.png)

## The one-paragraph version

An agent is a loop: a model reads the context, asks for tool calls, a **harness** runs them and feeds the results back,
until the job is done. The harness is the engine; **guardrails** are the brakes and the fences; an **orchestrator**
dispatches many agents like a fleet; a **dashboard** is the instrument panel that lets you watch it all. This book
walks through each part, using real systems as examples, and ends with a hands-on practice project
(Chapter 16): building your own agent dashboard to learn how agents behave.

## Table of contents

| # | Chapter | Status |
|---|---|---|
| 1 | [What an agent is: the loop](chapters/01-the-agent-loop.md) | Draft |
| 2 | [Harnesses: four ways to run the loop](chapters/02-harnesses.md) | Draft |
| 3 | [Defining agents: types, fork vs fresh, where they run](chapters/03-defining-agents.md) | Draft |
| 4 | [Multi-agent systems: subagents, orchestrators and patterns](chapters/04-multi-agent.md) | Draft |
| 5 | [Context engineering](chapters/05-context-engineering.md) | Outline |
| 6 | [Tools and integrations: built-in tools, MCP, skills, plugins](chapters/06-tools-and-integrations.md) | Outline |
| 7 | [Guardrails and security](chapters/07-guardrails-and-security.md) | Draft |
| 8 | [Hooks](chapters/08-hooks.md) | Draft |
| 9 | [Observability and dashboards](chapters/09-observability.md) | Draft |
| 10 | [Cost control](chapters/10-cost-control.md) | Outline |
| 11 | [Reliability and recovery](chapters/11-reliability.md) | Outline |
| 12 | [Evals and testing agents](chapters/12-evals-and-testing.md) | Outline |
| 13 | [Running agents unattended: background, worktrees, cloud, schedules](chapters/13-unattended-agents.md) | Outline |
| 14 | [Human in the loop and governance](chapters/14-human-in-the-loop-and-governance.md) | Outline |
| 15 | [Case study: a web admin console built by agents](chapters/15-case-study-admin-console.md) | Outline |
| 16 | [Practice project: ai-orchestration, an agent dashboard you build yourself](chapters/16-practice-project-ai-orchestration.md) | Outline |
| 17 | [Comparing agent ecosystems: Claude, OpenAI, GitHub Copilot, Google](chapters/17-ecosystem-comparison.md) | Draft |
| A | [Glossary (English / Vietnamese)](chapters/appendix-a-glossary.md) | Draft |
| B | [Sources](chapters/appendix-b-sources.md) | Draft |

## Guide for writers

- One chapter per file. Keep the header block (status, goal, reader outcome) and the "To write" list; remove an item
  once it is covered.
- Explain with one analogy, then show one real example (a config, a command, a short code sample), then list pitfalls.
- Every product fact gets a link to the official docs in Appendix B. Mark beta and research-preview features as such.
- No secrets, internal hostnames, private repos or company data in examples. Use neutral names (`my-dashboard`,
  `example.com`).
- Code samples must run. Never guess SDK names: copy them from the official docs.
- Language: English. The glossary keeps the Vietnamese terms.
