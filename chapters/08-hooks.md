# 8. Hooks

**Status:** Draft · **Goal:** the reader uses hooks for observability and policy without burning tokens.

- Hooks are **shell commands the harness runs on lifecycle events**: SessionStart, UserPromptSubmit, PreToolUse,
  PostToolUse, PreCompact, Stop, SubagentStart, SubagentStop, SessionEnd (see the docs for your version).
- **0 tokens** unless their output is fed back to the model (extra context from SessionStart or UserPromptSubmit, a
  block reason from PreToolUse). Keep the output empty or short.
- Uses: observability (write ids + event + time to a local log), policy (block dangerous commands), automation (lint
  after edit), notifications.
- The Agent SDK exposes the same hook points in code.

## To write
- A minimal observer hook and a minimal PreToolUse blocker, both tested.
- Hook security: hooks run with your user's rights; review third-party hooks.
