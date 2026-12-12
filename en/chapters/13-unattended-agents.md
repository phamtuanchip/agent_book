# 13. Running agents unattended: background, worktrees, cloud, schedules

**Status:** Draft · **Goal:** the reader can run agents in the background safely, and choose where they run.

> **In the car.** Some deliveries happen at night while the owner sleeps. That needs a car that can drive without
> someone watching, a separate lane so it cannot hit the other cars, a fixed route and timetable, a fuel card with a
> limit, and a phone that rings the owner only when something needs a decision.

## Where an unattended agent can run

| Option | Who hosts | Isolation | Keeps running when your laptop closes? | In the car |
|---|---|---|---|---|
| Local background agent (Claude Code, Agent view) | You | Same machine | No | Parked in your garage, engine running |
| Local + **git worktree** | You | Separate checkout | No | A separate bay in your garage |
| Claude Code on the web / cloud sessions ([docs](https://code.claude.com/docs/en/claude-code-on-the-web)) | Anthropic | Cloud sandbox per session | Yes | A car from the manufacturer's own fleet |
| Agents in CI ([GitHub Actions](https://code.claude.com/docs/en/github-actions)) | Your CI | CI runner | Yes | A delivery that starts when a parcel arrives |
| Your own service on the **Agent SDK** | You | Your containers | Yes | Your own fleet depot (Chapters 18-19) |
| **Managed Agents** (beta) | Anthropic, or a self-hosted sandbox | Per-session sandbox | Yes | Leased cars with chauffeurs |

## Worktrees: one lane per car

A git worktree is a second checkout of the same repository in another folder, on another branch. Two agents editing
in parallel then cannot overwrite each other's files. Claude Code supports running subagents in a temporary worktree
(`isolation: worktree` in an agent file, Chapter 3).

Each agent's work ends as a **branch**, which a human or a reviewer agent merges. Never let two unattended agents
write to the same branch.

## Watching and steering from elsewhere

- **Agent view** (`claude agents`, research preview) lists background sessions and their state.
- **Remote Control** lets you follow and steer a local session from the Claude app or the web
  ([remote control](https://code.claude.com/docs/en/remote-control)).
- Cloud sessions can be followed from the web and mobile apps.

These are the owner's phone in the car analogy: it should ring only for decisions.

## Schedules and triggers

| Trigger | Claude options |
|---|---|
| A clock ("every night at 2") | Scheduled tasks and routines in Claude Code ([routines](https://code.claude.com/docs/en/routines), [scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks)); Managed Agents scheduled deployments |
| An event (PR opened, issue labelled) | GitHub Actions / the GitHub app; your webhook → your dispatcher |
| A self-paced loop | `/loop` in Claude Code |
| A queue of jobs | Your platform's dispatcher (Chapter 19) |

## What may run without a human

Sort actions by how bad a mistake would be and whether it can be undone:

| Action | Unattended? |
|---|---|
| Read code, docs, logs; write a report | Yes |
| Edit files on a branch; run tests; open a **draft** PR | Yes, in a sandbox, with budgets |
| Comment on an issue or PR | Usually, with a disclosure footer and rate limits |
| Merge, deploy, change infrastructure | **No**: a human approves (Chapter 14) |
| Send e-mail or messages to people, spend money, delete data | **No** |

## Choosing

```text
Is it a quick personal task?            → local background agent (worktree if it edits)
Must it survive a closed laptop?        → cloud session, CI, or a service
Is it triggered by repository events?   → CI / GitHub app
Will other people or customers use it?  → your platform on the Agent SDK, or Managed Agents
Do you want to host nothing?            → Managed Agents (check data-retention needs)
```

## Pitfalls

- **Unattended = unlimited.** Always set turn, budget and time limits.
- **Two agents, one branch.**
- **Silent failure**: nobody notices the nightly job stopped a week ago. Alert on "did not run" too.
- **Approvals nobody sees**: an agent waiting for input at 3 a.m. is a stalled agent (Chapter 11).

## To write
- A nightly job end to end: schedule → agent → draft PR → notification, with its budget.
