# 17. Comparing agent ecosystems: Claude, OpenAI, GitHub Copilot, Google

**Status:** Draft · **Goal:** the reader sees which ecosystem has which building block, and what is unique to each.

> **In the car.** Anthropic is one manufacturer among several. OpenAI, GitHub (Copilot) and Google also build engines,
> chassis and finished cars, with different names for the same parts. A multi-brand dealer (an independent agent
> platform, [Chapter 18](18-agent-platform-architecture.md)) needs to know which parts are interchangeable (MCP,
> AGENTS.md, OpenTelemetry) and which are not.

> Snapshot of 2026-12-12. This market changes monthly: in 2026 Google replaced Gemini CLI with Antigravity CLI (`agy`)
> and is winding down Jules, and OpenAI is shutting down Agent Builder (AgentKit) in favour of the Agents SDK. Check each
> row against the sources before relying on it. Bracketed codes point to the sources list. "Not found" means it was not
> found in the docs, not that it cannot exist.

## Feature matrix

| # | Feature | Claude | OpenAI | GitHub Copilot | Google |
|---|---|---|---|---|---|
| 1 | Local coding-agent CLI | Yes: Claude Code [C1] | Yes: Codex CLI [O1] | Yes: Copilot CLI [P1] | Yes: Antigravity CLI. Gemini CLI is now enterprise/API-key only [G1][G10] |
| 2 | IDE integration | Yes: VS Code, JetBrains, desktop app [C2] | Yes: IDE extension, desktop app [O2] | Yes: agent mode in VS Code, Visual Studio, JetBrains and others [P2] | Yes: Antigravity app + many IDE extensions [G2] |
| 3 | Cloud / async agent that opens PRs | Yes: Claude Code on the web [C3] | Yes: Codex Cloud, `@codex` on PRs [O3] | Yes: cloud agent; assign an issue → draft PR [P3] | Partial: Antigravity Remote Agents [G2]; Jules winding down [G9] |
| 4 | Watch/steer from mobile or web | Yes: mobile/web app, Remote Control [C4] | Yes: ChatGPT app [O4] | Yes: GitHub Mobile Agent Tasks [P4] | Yes: Remote Control, web [G2] |
| 5 | SDK to embed the harness | Claude Agent SDK: Python, TS [C5] | Codex SDK (TS, Python), App Server; Agents SDK [O5][O6] | Copilot SDK: TS, Python, Go, .NET, Java, Rust (GA 2026-06; some pages still say preview) [P5] | Antigravity SDK (Python, preview) [G4]; ADK: Python, TS, Go, Java [G7] |
| 6 | Hosted agent runtime (vendor runs loop + sandbox) | Yes: Managed Agents (beta) [C6] | Partial: Codex Cloud is a product; Agents SDK sandboxes run on third-party providers [O6] | Partial: cloud agent + Agent Tasks REST API (preview) [P6] | Yes: Gemini API Managed Agents (preview) [G5], Agent Runtime (ex-Vertex AI Agent Engine) [G6] |
| 7 | Subagents / multi-agent | Yes: subagents, agent teams [C7] | Yes: Codex subagents [O7]; Agents SDK subagents "upcoming" [O6] | Yes: CLI subagents, SDK custom agents [P1] | Yes: subagents [G3]; ADK multi-agent [G7] |
| 8 | Custom agent definitions | Yes: `.claude/agents/*.md` [C7] | Yes: agent config files [O7] | Yes: Markdown + YAML frontmatter [P1] | Partial: plugins can bundle agents [G2] |
| 9 | Hooks / lifecycle events | Yes [C8] | Yes [O8] | Yes: CLI, cloud agent, SDK [P7] | Yes: JSON shell hooks; Gemini API agent hooks [G2][G5] |
| 10 | Permissions / OS sandbox | Yes: permission modes; Seatbelt/bubblewrap sandbox [C9] | Yes: approvals, sandbox, auto-review [O9] | Yes: allow/deny tools, local sandbox [P8] | Partial: review/auto modes; terminal sandbox off by default [G2] |
| 11 | MCP client / server | Client; server via `claude mcp serve` [C10] | Client; MCP-server mode removed in favour of App Server [O10] | Client; server not found; old Copilot Extensions replaced by MCP [P9] | Client + MCP Apps; server not found [G2] |
| 12 | Skills / plugins / marketplace | Yes [C11] | Yes: skills, plugins [O11] | Yes: skills, plugins, CLI extensions [P1] | Yes: skills, plugins (ex-extensions) [G1][G2] |
| 13 | Instruction files | CLAUDE.md, rules, auto memory; can read AGENTS.md [C12] | AGENTS.md [O12] | copilot-instructions.md, AGENTS.md, CLAUDE.md, GEMINI.md (varies by surface) [P2] | AGENTS.md; legacy GEMINI.md [G11][G2] |
| 14 | Observability | OpenTelemetry, analytics dashboard, cost tracking [C13] | Enterprise analytics, Compliance API; OTel only in third-party guides [O13] | OpenTelemetry for CLI, app, SDK [P10] | Partial: SDK observability, ADK tracing [G4][G7] |
| 15 | Scheduling / automation | Yes: Routines, `/loop`, scheduled tasks [C14] | Yes: scheduled tasks, event triggers [O14] | Yes: cloud-agent Automations [P11] | Yes: Automations (cron) [G2][G3] |
| 16 | Agent-to-agent protocol (A2A) | Not found | Not found | Not found (Copilot Studio is a separate product) | Yes: Google created A2A (v1); ADK exposes A2A [G8] |
| 17 | Pricing; CLI licence | Plans or API tokens [C15]; CLI proprietary [C16] | ChatGPT plans or API [O15]; CLI Apache-2.0 [O16] | Copilot plans; cloud agent uses Actions minutes + AI credits [P11]; CLI proprietary [P12] | AI Pro/Ultra, Enterprise or pay-as-you-go [G2]; Gemini CLI Apache-2.0, Antigravity CLI licence not found [G10] |

## What is unique to each

- **Claude:** the vendor-hosted, self-configurable agent runtime that is furthest along (Managed Agents, beta, billed per
  session-hour plus tokens), and the most documented OS-level sandbox for the local agent.
- **OpenAI:** the only current flagship coding CLI that is open source (Apache-2.0). Integration moved from an MCP
  server to a JSON-RPC App Server.
- **GitHub Copilot:** the deepest GitHub integration (an issue becomes a PR, automations on repository events) and the
  widest SDK language coverage.
- **Google:** created A2A and builds it into ADK and Agent Runtime, and has the widest IDE reach, but its line-up
  changed the most in 2026.
- **Converging:** all four now have a CLI, IDE support, hooks, MCP clients, skills/plugins, subagents and scheduling.
  Instruction files are converging on **AGENTS.md**.

## What this means for builders

- Concepts from this book (loop, harness, guardrails, hooks, observability) transfer across ecosystems; the names
  differ.
- Keep project instructions portable (AGENTS.md plus a thin vendor-specific file), keep tools behind MCP, and keep your
  monitor fed by open formats (OpenTelemetry, hooks writing JSON).

## Sources

- **C1** https://code.claude.com/docs/en/overview · **C2** https://code.claude.com/docs/en/vs-code, https://code.claude.com/docs/en/jetbrains · **C3** https://code.claude.com/docs/en/claude-code-on-the-web · **C4** https://code.claude.com/docs/en/remote-control, https://code.claude.com/docs/en/mobile · **C5** https://code.claude.com/docs/en/agent-sdk/overview · **C6** https://platform.claude.com/docs/en/managed-agents/overview · **C7** https://code.claude.com/docs/en/sub-agents, https://code.claude.com/docs/en/agent-teams · **C8** https://code.claude.com/docs/en/hooks · **C9** https://code.claude.com/docs/en/permission-modes, https://code.claude.com/docs/en/sandboxing · **C10** https://code.claude.com/docs/en/mcp · **C11** https://code.claude.com/docs/en/skills, https://code.claude.com/docs/en/plugins/overview · **C12** https://code.claude.com/docs/en/memory · **C13** https://code.claude.com/docs/en/monitoring-usage, https://code.claude.com/docs/en/analytics · **C14** https://code.claude.com/docs/en/routines, https://code.claude.com/docs/en/scheduled-tasks · **C15** https://code.claude.com/docs/en/costs · **C16** https://github.com/anthropics/claude-code/blob/main/LICENSE.md
- **O1** https://learn.chatgpt.com/docs/codex/cli · **O2** https://learn.chatgpt.com/docs/codex/ide · **O3** https://learn.chatgpt.com/docs/cloud, https://developers.openai.com/codex/integrations/github · **O4** https://learn.chatgpt.com/docs/mobile · **O5** https://learn.chatgpt.com/docs/codex-sdk, https://learn.chatgpt.com/docs/app-server · **O6** https://openai.com/index/the-next-evolution-of-the-agents-sdk/ · **O7** https://learn.chatgpt.com/docs/agent-configuration/subagents · **O8** https://learn.chatgpt.com/docs/hooks · **O9** https://learn.chatgpt.com/docs/sandboxing, https://learn.chatgpt.com/docs/agent-approvals-security · **O10** https://learn.chatgpt.com/docs/extend/mcp, https://learn.chatgpt.com/docs/mcp-server · **O11** https://learn.chatgpt.com/docs/skills-and-plugins · **O12** https://learn.chatgpt.com/docs/agent-configuration/agents-md · **O13** https://learn.chatgpt.com/docs/enterprise/workspace-analytics · **O14** https://learn.chatgpt.com/docs/automations · **O15** https://learn.chatgpt.com/docs/pricing · **O16** https://github.com/openai/codex · **O17** https://openai.com/index/introducing-agentkit/
- **P1** https://docs.github.com/en/copilot/concepts/agents/copilot-cli/comparing-cli-features · **P2** https://docs.github.com/en/copilot/reference/custom-instructions-support · **P3** https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-github · **P4** https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-mobile · **P5** https://github.blog/changelog/2026-06-02-copilot-sdk-is-now-generally-available/ · **P6** https://github.blog/changelog/2026-05-13-start-copilot-cloud-agent-tasks-via-the-rest-api/ · **P7** https://docs.github.com/en/copilot/reference/hooks-reference · **P8** https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools · **P9** https://github.blog/changelog/2025-09-24-deprecate-github-copilot-extensions-github-apps/ · **P10** https://docs.github.com/en/copilot/reference/enterprise-administrators/opentelemetry-reference · **P11** https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-automations · **P12** https://github.com/github/copilot-cli/blob/main/LICENSE.md
- **G1** https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ · **G2** https://antigravity.google/docs/features · **G3** https://antigravity.google/blog/google-io-2026-feature-deep-dive · **G4** https://antigravity.google/blog/introducing-google-antigravity-sdk · **G5** https://ai.google.dev/gemini-api/docs/agents · **G6** https://docs.cloud.google.com/gemini-enterprise-agent-platform/release-notes · **G7** https://google.github.io/adk-docs · **G8** https://github.com/a2aproject/A2A · **G9** (secondary) https://techradar.com/pro/google-kills-off-jules-its-ai-coding-agent-which-promised-to-do-all-the-jobs-you-didnt-want-to · **G10** https://github.com/google-gemini/gemini-cli · **G11** https://docs.flutter.dev/ai/antigravity-cli

Caveats from the research: the Codex subagent file format, the Codex OpenTelemetry config, the Copilot IDE list and
`claude mcp serve` were confirmed only from search snippets; the Jules shutdown dates come from a secondary source.
