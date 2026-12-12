# 3. Defining agents: types, fork vs fresh, where they run

**Status:** Draft · **Goal:** the reader can write an agent definition, choose fork or fresh, and choose where it runs.

> **In the car.** Before a trip you pick a vehicle spec: which car (the model), which equipment it carries (the tools),
> and the handbook the driver follows (the system prompt). A delivery van and a tow truck are both "cars", but you do
> not send the tow truck to deliver flowers. When you send someone on an errand you choose between a **courier** handed
> a written note (fresh) and a **co-driver** who rode along and heard everything (fork).

## An agent = prompt + tools + model (+ limits)

Whatever the harness, an agent definition has the same four parts:

| Part | Question it answers | In the car |
|---|---|---|
| System prompt | Who are you, what is your job, what are the rules? | The driver's handbook |
| Tools | What may you touch? | The equipment fitted to this vehicle |
| Model (and effort) | How capable, how fast, how expensive? | Which driver, how carefully they drive |
| Limits | How far, how much? | Speed limiter, fuel card limit |

The three Claude harnesses store it differently:

| Harness | Where the definition lives |
|---|---|
| Claude Code | A Markdown file with YAML frontmatter in `.claude/agents/<name>.md` (project) or `~/.claude/agents/` (user) ([subagents](https://code.claude.com/docs/en/sub-agents)) |
| Agent SDK | `AgentDefinition(...)` objects passed in `agents={...}`, or the same Markdown files ([SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)) |
| Managed Agents | A stored, versioned **agent** object referenced by ID ([overview](https://platform.claude.com/docs/en/managed-agents/overview)) |

## A complete agent file

A read-only reviewer for Claude Code, `.claude/agents/reviewer.md`:

```markdown
---
name: reviewer
description: Reviews a diff for bugs, security problems and missing tests. Use after code changes, before a commit.
tools: Read, Glob, Grep
model: sonnet
effort: medium
maxTurns: 20
---

You review code changes. You never edit files.

1. Read the changed files and the tests next to them.
2. Report, in order of severity: bugs, security problems, missing tests, readability.
3. For each finding give the file, the line, what is wrong and a concrete fix.
4. If you find nothing serious, say so in one line. Do not invent problems.
```

Only `name` and `description` are required. The body becomes the subagent's system prompt; the subagent does **not**
receive Claude Code's own system prompt. Other useful fields include `disallowedTools`, `permissionMode`, `skills`,
`mcpServers`, `hooks`, `memory`, `background` and `isolation: worktree` (see the docs for the full list).

The `description` is not documentation for humans: it is what the parent model reads to decide **when** to delegate.
Write it as a trigger ("Use after code changes, before a commit").

The same agent in the Agent SDK:

```python
from claude_agent_sdk import AgentDefinition, ClaudeAgentOptions

options = ClaudeAgentOptions(
    allowed_tools=["Read", "Glob", "Grep", "Agent"],   # "Agent" lets the main agent delegate
    agents={
        "reviewer": AgentDefinition(
            description="Reviews a diff for bugs, security problems and missing tests.",
            prompt="You review code changes. You never edit files. ...",
            tools=["Read", "Glob", "Grep"],
            model="sonnet",
            maxTurns=20,
        )
    },
)
```

Note the camelCase `maxTurns`, `disallowedTools` and `mcpServers` in Python's `AgentDefinition`: they match the wire
format ([SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)).

## Agent types are open-ended

- **Built-in** in Claude Code: `general-purpose` (all tools), `Explore` (fast read-only search), `Plan` (designs an
  implementation, no edits) and a few helpers.
- **Plugin agents**, namespaced by plugin (Chapter 6).
- **Your own**: any number of files or `AgentDefinition`s.

When names collide, the higher-priority location wins: managed (organization) settings, then the `--agents` flag, then
the project's `.claude/agents/`, then the user's `~/.claude/agents/`, then plugins. In the SDK, programmatic `agents`
override a file with the same name.

## Fresh vs fork

| | Fresh subagent | Fork |
|---|---|---|
| Starts with | Its own system prompt + the brief it is given (+ project CLAUDE.md) | A copy of the caller's whole conversation |
| Needs a good brief? | Yes, everything it needs must be in the prompt | No, it already knows the story |
| Context cost per turn | Small | Large: the whole parent history, every turn |
| Good for | Well-scoped errands: search, review, run tests | Trying an alternative from the same point; "what if" branches |
| In the car | A courier with a note | A co-driver who heard everything |

A worked example. The parent conversation holds 60,000 tokens. The errand takes 10 turns and reads about 2,000 new
tokens per turn.

- **Fresh**, with a 1,500-token brief and a 4,000-token system prompt: context starts near 5,500 and ends near 25,500.
  Summed input over 10 turns ≈ 10 × 5,500 + 2,000 × 45 = **145,000 tokens**.
- **Fork**: context starts near 60,000 and ends near 80,000. Summed input ≈ 10 × 60,000 + 2,000 × 45 =
  **690,000 tokens**, almost five times more. Caching softens this (the inherited prefix is cached), but the context
  limit and the per-turn size remain.

Rule: **fresh by default**; fork only when the history itself is the input. A fork should not delegate further.

In the SDK you can forbid forks with `disallowed_tools=["Agent(fork)"]`. Hooks and stream messages report the
`agent_type`, which a monitor can display (Chapter 9).

## Where an agent runs (independent of its type)

| Where | Isolation | When |
|---|---|---|
| Same folder, foreground | None: shares your files | Quick, interactive work |
| Same folder, background | None | Long reads; you keep working |
| Git worktree (`isolation: worktree`) | Separate checkout of the same repo | Parallel edits that must not collide (Chapter 13) |
| Remote sandbox (cloud session, container, Managed Agents environment) | Separate machine | Untrusted work, long runs, unattended work |

In the car: the same van can drive in your street, in a separate lane, or on a closed test track.

## Writing a good system prompt for an agent

- **Role and goal** in one or two sentences.
- **Steps** the agent should normally follow, numbered.
- **Rules that matter** (never edit, never push), and, for anything dangerous, also enforce them in a hard layer
  (Chapter 7): a prompt is advice, not a lock.
- **What "done" looks like** and the shape of the final report.
- **What to do when stuck**: report and stop, rather than guess.

Anthropic's guidance on [context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
recommends prompts at the "right altitude": specific enough to guide, general enough not to hard-code brittle logic.

## Pitfalls

- **A vague description**, so the parent never delegates, or delegates everything.
- **Inherited tools by accident.** Omitting `tools` gives the subagent every tool available to subagents.
- **A fork for a simple errand**, paying for the whole history on every turn.
- **Rules only in the prompt** for things that must never happen.

## To write
- A small library of starter agents (reviewer, test-runner, doc-writer, researcher) with tested tool lists.
- How agent definitions are versioned and reviewed like code (Chapter 14).
