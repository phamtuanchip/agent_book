# 11. Reliability and recovery

**Status:** Draft · **Goal:** agent work survives stalls, crashes and bad turns.

> **In the car.** Cars break down. A professional fleet plans for it: regular maintenance, a spare tyre, roadside
> assistance, a driver who calls in at every stop, and deliveries handed over as they are made rather than all at the
> end of the day. If the van breaks down at four in the afternoon, the morning's deliveries are already safe.

## What goes wrong

| Failure | Example | Typical cause |
|---|---|---|
| Stall | The agent stops producing events | Waiting for an approval nobody sees; a hung command; a lost connection |
| Crash | The process or container dies | Out of memory, node restart, deploy |
| Loop | The agent repeats the same failing step | Bad brief, a tool error it cannot read |
| Limit hit | `error_max_turns`, `error_max_budget_usd` | Task bigger than the budget |
| API errors | Rate limits (429), overload, timeouts | Load, wide fan-outs |
| Wrong result | Tests pass but the behaviour is wrong | Weak acceptance checks |
| Lost work | Done, but never saved | Saving only at the end |

## Save early, save often

A real failure: a delegated remote agent passed its tests, never pushed, stalled, and the whole result was lost when
its sandbox was reclaimed. The restart ran with mandatory small pushes and finished.

Rules:

- Delegated agents **commit and push in small steps**, or upload artifacts as they go.
- Git (or object storage) is the source of truth, not the agent's memory or its sandbox disk.
- Put the rule in the brief **and** check it from outside (a monitor that alerts on "running, no new commits").

## Sessions and resumption

The Agent SDK keeps a session transcript and lets you **resume** by `session_id` or **fork** a session
([sessions](https://code.claude.com/docs/en/agent-sdk/sessions)). By default transcripts live on the local disk of the
process; they do not survive a container restart. To resume on another host, configure a **`SessionStore`** adapter
that mirrors transcripts to your own backend ([session storage](https://code.claude.com/docs/en/agent-sdk/session-storage)).
Working files and memory files need their own storage (a volume, an object-store sync).

```python
options = ClaudeAgentOptions(resume=session_id, session_store=my_store)   # continue on any host
```

Watch for `mirror_error` system messages: when a batch cannot be written to the store, the SDK drops it and continues.

When a run ends on a limit (`error_max_turns`), the result still carries `session_id`: resume with a higher limit
instead of starting again.

## Timeouts, retries and idempotency

- The Anthropic SDKs already retry transient API errors (default 2 retries); do not wrap them in your own retry loop.
- A whole agent **job** is a different matter: retry it only if it is **idempotent** (running it twice does no harm),
  or if it resumes from its own saved progress.
- The SDK has no top-level session timeout: bound runs with `max_turns` and a wall-clock timeout in your dispatcher
  ([hosting: known limitations](https://code.claude.com/docs/en/agent-sdk/hosting)).
- Retries: bounded count, exponential backoff with jitter, and a dead-letter state you look at.

In [`code/garage/dispatcher.py`](../../code/garage/dispatcher.py) a crashing runner marks the job `failed` and records the
error; the dispatcher itself keeps going. That is the minimum. Add automatic retry only for agents you have marked
idempotent.

## Stuck-agent detection

A monitor (Chapter 9) can see a stall that the agent itself cannot:

- **Running, no events for N minutes** → probably hung.
- **Running, no commits or artifacts for N minutes** on a coding job → probably looping.
- **Waiting for input** → a human must look.

Response: stop it, read the transcript, restart **with a better brief**, not with the same one.

## Checkpoints and rewind

Claude Code can rewind file changes to an earlier checkpoint; the SDK has `enable_file_checkpointing`. Git branches do
the same for anything committed. Prefer git: it is shared, reviewed and survives the machine.

## Model and SDK changes

- Models are retired on a published schedule; pin model IDs in agent specs and plan migrations
  ([models overview](https://platform.claude.com/docs/en/about-claude/models/overview)).
- The Agent SDK bundles a Claude Code binary pinned to the SDK version: take patch releases, read the changelog before
  minor ones ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).
- Re-run your evals (Chapter 12) before switching either. In the car: a new model year needs a new inspection.

## Checklist for long-running delegated work

```text
[ ] The brief says: commit and push (or upload) after each finished step
[ ] max_turns and max_budget_usd are set; a wall-clock timeout exists in the dispatcher
[ ] The session transcript is mirrored to durable storage (SessionStore)
[ ] The working directory is on a volume, or the work is pushed before the container ends
[ ] A monitor alerts on: needs input, no events for N min, no commits for N min
[ ] On a limit hit, the job can resume from its session_id
[ ] The job is idempotent, or it is not retried automatically
[ ] The final report lists what was saved and where
```

## Pitfalls

- **Trusting the sandbox disk.**
- **Retrying a non-idempotent job** (it sends the e-mail twice).
- **Restarting with the same brief** that caused the loop.
- **Unpinned models** that change under a working agent.

## To write
- A `SessionStore` example backed by SQLite or an object store, with the conformance tests from the docs.
