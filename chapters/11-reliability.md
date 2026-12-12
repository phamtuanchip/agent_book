# 11. Reliability and recovery

**Status:** Outline · **Goal:** agent work survives stalls, crashes and bad turns.

- **Save early**: delegated agents commit and push in small steps. A real failure: a remote agent passed its tests but
  never pushed, stalled, and the whole result was lost.
- Checkpoints / rewind in Claude Code; git as the source of truth.
- Idempotent re-runs, timeouts, bounded retries with backoff.
- Stuck-agent detection: "idle" in a monitor while no commits land → stop and restart with a better brief.

## To write
- A checklist for long-running delegated work.
