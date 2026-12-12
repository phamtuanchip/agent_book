# 4. Multi-agent systems: subagents, orchestrators and patterns

**Status:** Draft · **Goal:** the reader knows when delegation pays off and how to keep it under control.

## Subagents
An agent can spawn a subagent only if its tool list includes the spawn tool. Each subagent has its own context window
and its own tokens; the parent sees only the final summary. Trees can be several levels deep
(parent → child → grandchild).

## Harness vs orchestrator
- The **harness** runs one agent's loop (one car's engine).
- An **orchestrator / agent pool** runs many agents: dispatch, parallel or pipeline, collect, retry, stop, budgets (the
  fleet dispatcher). A harness can orchestrate lightly (subagents, workflows); a real pool is your own service (e.g. on
  the Agent SDK) or Managed Agents multi-agent.

## Patterns
Pipeline · fan-out / fan-in · independent verifier · lead + specialists.

## Pitfalls
- The cost is the sum of every agent; depth and fan-out explode it.
- Summaries lose detail; a delegated agent tends to confirm the hypothesis it was handed.
- Delegated work that is not saved is lost when the agent stalls: commit and push in small steps (see Chapter 11).

## To write
- When NOT to delegate (a handful of tool calls, known targets).
- How to write a good brief: goal, what was ruled out, scope, expected report.
