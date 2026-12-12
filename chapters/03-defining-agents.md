# 3. Defining agents: types, fork vs fresh, where they run

**Status:** Draft · **Goal:** the reader can write an agent definition and choose how it runs.

## An agent = prompt + tools + model
In Claude Code, an agent type is a Markdown file with frontmatter in `.claude/agents/<name>.md` (project) or
`~/.claude/agents/` (user): a system prompt, an allowed tool list and a model. In the Agent SDK the same thing is passed
as options; in Managed Agents it is a stored, versioned agent object.

## Types are open-ended
- Built-in: general-purpose, Explore (read-only search), Plan (architect), claude-code-guide, statusline-setup, and a
  catch-all.
- Plugin agents (namespaced, e.g. `plugin:agent`).
- Your own: any number of agent files (reviewer, QA, spec writer…).

## Fork vs fresh
- **Fresh**: starts empty and knows only the brief it is given. Cheaper context; the brief must be complete.
- **Fork**: a copy of the caller that inherits the whole conversation. It needs no brief but starts with a large
  context, so every turn costs more. A fork should not delegate further.
- The caller chooses in the spawn call. Hooks report an `agent_type`, which a monitor can display.

## Where it runs (independent of the type)
The same folder, an isolated git worktree, or a remote cloud sandbox; in the foreground or in the background.

## To write
- A complete example agent file with a read-only tool list.
- When to choose fork vs fresh, with token numbers.
