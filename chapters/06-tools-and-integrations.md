# 6. Tools and integrations

**Status:** Outline · **Goal:** the reader gives agents exactly the tools they need, and no more.

## What Claude already offers (verify in the docs)
- Built-in tools: file read/write/edit, bash, glob/grep, web search/fetch, notebooks.
- **MCP servers**: connect agents to external systems (Jira, GitHub, databases, Slack…) through a standard protocol.
- **Plugins and marketplaces**: bundles of skills, agents, commands, hooks and MCP servers, installable and updatable.
- **Slash commands** and built-in review commands (code review, security review, simplify).
- Deferred tools / tool search: load large tool sets on demand.

## Skills vs agents vs commands
- Skill = knowledge and steps loaded into the current agent.
- Agent = a separate worker with its own context and tools.
- Command = a shortcut the user types.

## To write
- Least-privilege tool lists per agent role.
- Writing an MCP server vs a skill: when each is right.
