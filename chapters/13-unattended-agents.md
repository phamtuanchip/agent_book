# 13. Running agents unattended

**Status:** Outline · **Goal:** the reader can run agents in the background safely.

## What Claude already offers (verify in the docs)
- Background agents and Agent view (`claude agents`, attach / logs / stop).
- **Git worktrees** for isolated parallel work.
- **Claude Code on the web / cloud sessions** (`--cloud`, `--teleport`), which keep running with the laptop closed.
- **Remote Control** to watch and steer a local session from the Claude mobile app or the web.
- Scheduled tasks and loops (cron-like routines; self-paced `/loop`), workflows for multi-agent runs.
- Agents in CI (e.g. a GitHub app or Actions), and Managed Agents scheduled deployments.

## To write
- Choosing between a local background agent, a worktree, the cloud and Managed Agents.
- What may run without a human (Chapter 14).
