# Appendix B. Sources and further reading (checked 2026-12-12)

Official sources first. Features marked *beta* or *research preview* change often; check the live page before relying
on a detail. Chapter 17 has its own source list for the other vendors.

## Start here (for complete beginners)

- Building effective agents (workflows vs agents, the five patterns), Anthropic, Dec 2024:
  https://www.anthropic.com/engineering/building-effective-agents
- How Claude Code works (the agentic loop, in plain words): https://code.claude.com/docs/en/how-claude-code-works
- Claude Agent SDK overview: https://code.claude.com/docs/en/agent-sdk/overview
- Agent SDK quickstart: https://code.claude.com/docs/en/agent-sdk/quickstart
- Claude models overview: https://platform.claude.com/docs/en/about-claude/models/overview
- Pricing: https://platform.claude.com/docs/en/about-claude/pricing

## The loop and the harnesses (Chapters 1-3)

- Tool use overview (Messages API): https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- Context windows: https://platform.claude.com/docs/en/build-with-claude/context-windows
- Agent SDK, agent loop (message types, limits, permission modes, result subtypes):
  https://code.claude.com/docs/en/agent-sdk/agent-loop
- Agent SDK, Python reference: https://code.claude.com/docs/en/agent-sdk/python
- Agent SDK, sessions: https://code.claude.com/docs/en/agent-sdk/sessions · session storage:
  https://code.claude.com/docs/en/agent-sdk/session-storage
- Managed Agents overview (beta): https://platform.claude.com/docs/en/managed-agents/overview · quickstart:
  https://platform.claude.com/docs/en/managed-agents/quickstart · self-hosted sandboxes:
  https://platform.claude.com/docs/en/managed-agents/self-hosted-sandboxes
- Claude Code subagents (file format, built-in agents, forks): https://code.claude.com/docs/en/sub-agents
- Agent SDK subagents (`AgentDefinition`, depth/concurrency/spend caps): https://code.claude.com/docs/en/agent-sdk/subagents
- Python Agent SDK source and changelog: https://github.com/anthropics/claude-agent-sdk-python
- Agent SDK demos: https://github.com/anthropics/claude-agent-sdk-demos

## Multi-agent (Chapter 4)

- How we built our multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Dynamic workflows in Claude Code: https://code.claude.com/docs/en/workflows
- Agent teams: https://code.claude.com/docs/en/agent-teams

## Context and tools (Chapters 5-6)

- Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Prompt engineering overview: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
- Memory and CLAUDE.md: https://code.claude.com/docs/en/memory
- Skills: https://code.claude.com/docs/en/skills · Equipping agents with Agent Skills:
  https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- Writing effective tools for agents: https://www.anthropic.com/engineering/writing-tools-for-agents
- Agent SDK custom tools (`@tool`, `create_sdk_mcp_server`): https://code.claude.com/docs/en/agent-sdk/custom-tools
- Agent SDK and MCP: https://code.claude.com/docs/en/agent-sdk/mcp · Claude Code and MCP: https://code.claude.com/docs/en/mcp
- Introducing the Model Context Protocol: https://www.anthropic.com/news/model-context-protocol
- MCP specification: https://modelcontextprotocol.io/specification/2025-06-18
- Plugins: https://code.claude.com/docs/en/plugins/overview

## Safety, hooks, observability (Chapters 7-9)

- Agent SDK permissions: https://code.claude.com/docs/en/agent-sdk/permissions
- Permission modes (including auto mode): https://code.claude.com/docs/en/permission-modes
- Sandboxing: https://code.claude.com/docs/en/sandboxing · Beyond permission prompts (engineering post):
  https://www.anthropic.com/engineering/claude-code-sandboxing
- Agent SDK secure deployment: https://code.claude.com/docs/en/agent-sdk/secure-deployment
- Claude Code hooks (events, stdin JSON, exit codes): https://code.claude.com/docs/en/hooks
- Agent SDK hooks: https://code.claude.com/docs/en/agent-sdk/hooks
- Settings: https://code.claude.com/docs/en/settings
- Agent view: https://code.claude.com/docs/en/agent-view
- Status line: https://code.claude.com/docs/en/statusline · costs and `/usage`: https://code.claude.com/docs/en/costs
- Remote Control: https://code.claude.com/docs/en/remote-control
- Monitoring (OpenTelemetry): https://code.claude.com/docs/en/monitoring-usage
- Agent SDK observability: https://code.claude.com/docs/en/agent-sdk/observability
- Team analytics: https://code.claude.com/docs/en/analytics
- Claude Code Analytics API: https://platform.claude.com/docs/en/manage-claude/claude-code-analytics-api
- Usage and Cost Analytics API: https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api
- Managed Agents session observability: https://platform.claude.com/docs/en/managed-agents/session-observability

## Cost, reliability, evals (Chapters 10-12)

- Agent SDK cost tracking: https://code.claude.com/docs/en/agent-sdk/cost-tracking
- Effective harnesses for long-running agents: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Define success criteria and build evaluations: https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
- Anthropic engineering blog (index): https://www.anthropic.com/engineering

## Unattended agents and governance (Chapters 13-14)

- Claude Code on the web: https://code.claude.com/docs/en/claude-code-on-the-web
- Sessions: https://code.claude.com/docs/en/sessions
- Routines: https://code.claude.com/docs/en/routines · scheduled tasks: https://code.claude.com/docs/en/scheduled-tasks
- GitHub Actions: https://code.claude.com/docs/en/github-actions
- Agent SDK licence, terms and branding: see "License and terms" and "Branding guidelines" in
  https://code.claude.com/docs/en/agent-sdk/overview · Commercial Terms: https://www.anthropic.com/legal/commercial-terms

## Building a platform (Chapters 18-19)

- Hosting the Agent SDK (subprocess model, session patterns, resources, multi-tenant isolation, known limitations):
  https://code.claude.com/docs/en/agent-sdk/hosting
- Hosting cookbook (Docker, Modal, Kubernetes): https://github.com/anthropics/claude-cookbooks/tree/main/claude_agent_sdk/hosting
- Scaling Managed Agents: decoupling the brain from the hands: https://www.anthropic.com/engineering/managed-agents
- OpenTelemetry semantic conventions for generative AI: https://opentelemetry.io/docs/specs/semconv/gen-ai/
- AGENTS.md: https://agents.md
- A2A protocol: https://github.com/a2aproject/A2A
- Claude API docs (home): https://platform.claude.com/docs

## How these were checked

Pages on code.claude.com, platform.claude.com and anthropic.com were opened on 2026-12-12; code samples were checked
against `claude-agent-sdk` 0.2.193 and `anthropic` 2.20.0 from PyPI. The MCP specification, OpenTelemetry, AGENTS.md
and GitHub links are the projects' own sites, linked from the official docs, and were not re-opened for this edition.
