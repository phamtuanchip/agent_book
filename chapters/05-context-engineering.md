# 5. Context engineering

**Status:** Outline · **Goal:** the reader controls what the model sees, and so its quality and cost.

## What Claude already offers (verify in the docs)
- **CLAUDE.md** at user, project and folder level: standing instructions loaded into every session.
- **Skills**: packaged instructions plus files, loaded only when a task matches their description (cheap until used).
- **Memory**: persistent notes across sessions (Claude Code memory; the Messages API memory tool).
- **Compaction**: the conversation is summarized automatically when it gets long; context editing clears old tool
  results.
- **Plan mode**: explore and agree on a plan before any edit.
- **Output styles**: change how the agent writes without changing what it does.

## To write
- What belongs in CLAUDE.md vs a skill vs an agent prompt.
- Keeping instructions consistent (contradictory rules degrade quality).
- Prompt caching and why a stable prefix matters.
