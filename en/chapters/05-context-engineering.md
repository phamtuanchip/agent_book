# 5. Context engineering

**Status:** Draft · **Goal:** the reader controls what the model sees, and so its quality and its cost.

> **In the car.** The driver sees only what is in front of the windscreen, in the mirrors and in the papers on the
> passenger seat. A windscreen covered in sticky notes hides the road. A good fleet gives each driver a short handbook
> in the glovebox, specialist manuals they take out only when needed, a logbook for things that must be remembered
> between trips, and a habit of summarizing a long trip so far before carrying on.

## Why context is the whole game

The model knows nothing about your project except what is in its **context window** on this turn: the system prompt,
tool definitions, instruction files, the conversation, and every tool result so far. Two consequences:

- **Quality**: missing facts lead to guesses; contradictory or noisy facts lead to worse answers. Anthropic calls
  context "a critical but finite resource" and notes that recall degrades as the context grows
  ([Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).
- **Cost**: every token in the context is billed again on every turn (Chapter 1).

**Context engineering** is choosing what goes in, when, and what comes out. The guiding idea from the same article:
find "the smallest possible set of high-signal tokens" for the task.

## What fills the context (Agent SDK / Claude Code)

From the [agent loop docs](https://code.claude.com/docs/en/agent-sdk/agent-loop):

| Source | When it loads | Impact |
|---|---|---|
| System prompt | Every request | Small, fixed, cached |
| CLAUDE.md files | Session start | In every request, cached |
| Tool definitions | Every request for core tools; MCP tools on demand via tool search | Many tools = big fixed cost |
| Skill descriptions | Session start | Short; full skill loads only when used |
| Conversation history | Grows every turn | Usually the biggest part |

## The toolbox

| Tool | What it is | In the car |
|---|---|---|
| **CLAUDE.md** | Standing instructions loaded into every session, at user, project and folder level ([memory](https://code.claude.com/docs/en/memory)) | The handbook in the glovebox |
| **Skills** | A folder with a `SKILL.md` (name, description, instructions) plus scripts or references; only the description loads up front, the rest when the task matches ([skills](https://code.claude.com/docs/en/skills), [Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)) | A specialist manual taken out when needed |
| **Memory** | Notes kept across sessions: Claude Code's auto memory; on the API the memory tool (`memory_20250818`) where your code stores the files | The logbook |
| **Compaction** | Summarizing older history when the context gets long; the SDK emits a `compact_boundary` message | Writing "trip so far" on one page |
| **Context editing** (API, beta) | Clearing old tool results or thinking blocks before the model sees them | Throwing away old receipts |
| **Subagents** | Doing a reading-heavy job in a separate context and returning a summary (Chapter 4) | Sending a courier |
| **Plan mode** | Exploring and agreeing a plan before any edit | Planning the route before starting the engine |
| **Prompt caching** | Re-using a stable prefix at a lower price ([docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)) | A season pass for the daily road |

## What goes where

| Kind of information | Put it in | Why |
|---|---|---|
| Rules for every task in this repo (build command, style, "never commit secrets") | Project **CLAUDE.md** | Loaded every time, survives compaction |
| Your personal preferences across projects | User CLAUDE.md | Same, but only for you |
| A procedure used sometimes (release steps, writing a migration, a report format) | A **skill** | Costs almost nothing until used |
| Who this agent is and how it works | The **agent's system prompt** (Chapter 3) | Specific to one role |
| Facts discovered during work that must survive the session | **Memory** or a file in the repo | Not lost when the session ends |
| The task itself and its acceptance criteria | The **prompt** | Changes every time |
| Big reference material (API docs, logs) | A file the agent reads on demand, or a subagent | Do not pay for it on every turn |

Persistent rules belong in CLAUDE.md rather than the first prompt: compaction may summarize the first prompt away,
while CLAUDE.md is re-injected on every request ([agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).
You can even tell the compactor what to keep:

```markdown
# Summary instructions

When summarizing this conversation, always preserve:
- The current task objective and acceptance criteria
- File paths that have been read or modified
- Test results and error messages
- Decisions made and the reasoning behind them
```

## A good CLAUDE.md

This book's own [CLAUDE.md](../../CLAUDE.md) is a fair model: short, imperative, specific to the repo.

- **Short**: under a page. Every line is paid for on every turn.
- **Specific**: "run `pytest -q` before committing", not "write good code".
- **Consistent**: one rule per topic. Contradictory rules ("always ask" / "never stop to ask") make behaviour worse
  and harder to debug.
- **Pointers, not copies**: "see docs/release.md for the release steps" instead of pasting them.
- **Maintained**: review it like code; delete rules the project has outgrown.

## Prompt caching: why a stable prefix matters

The API caches by **exact prefix**: tools, then system, then messages. Any byte that changes early in the request
invalidates everything after it. Practical rules
([prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)):

- Put stable content first (system prompt, tool list, instruction files); put changing content (the task, timestamps,
  IDs) after it.
- Do not put the current time or a random ID in the system prompt.
- Keep the tool list in a fixed order; adding or removing a tool mid-session breaks the cache.
- Check `usage.cache_read_input_tokens` in responses: zero on repeated requests means something invalidates the prefix.

Claude Code and the Agent SDK cache the system prompt, tool definitions and CLAUDE.md automatically.

## A context budget for one agent

Before you ship an agent, write down its budget, like a fuel plan:

```text
system prompt        3,000
tool definitions     5,000   (8 tools; MCP tools deferred through tool search)
CLAUDE.md            1,500
skills (descriptions)  500
task                   500
----------------------------
fixed per turn      10,500   cached after the first turn
growth per turn     ~2,000   keep tool outputs short: head/tail logs, grep before read
compaction at       the harness default; long reads go to a subagent
```

## Pitfalls

- **Dumping everything** into CLAUDE.md "just in case".
- **Huge tool outputs**: a 5,000-line log read once stays for every later turn. Use `grep`, `head`, `tail`.
- **Too many tools**: each definition costs tokens and makes the choice harder. Defer or remove them (Chapter 6).
- **Instructions only in the first message** of a long session: they may be compacted away.
- **Cache breakers**: a timestamp in the system prompt, a shuffled tool list.

## To write
- A before/after measurement: the same task with a bloated and a trimmed CLAUDE.md (tokens, quality).
- A skill example with a script, tested.
