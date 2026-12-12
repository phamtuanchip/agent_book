# 1. What an agent is: the loop

**Status:** Draft · **Goal:** the reader can explain an agent in one sentence and estimate what a run costs.

## The loop

1. The context (system prompt + task + history) is sent to the model.
2. The model replies with text, or with one or more **tool calls** (read a file, run bash, search the web…).
3. The **harness** runs those tools after permission checks and appends the results to the context.
4. Repeat until the model stops calling tools.

The model only thinks and proposes; the harness is what acts.

## Cost model

Every turn bills the whole context in plus the output. Large files and logs grow the context, and with it the bill.
Prompt caching makes the repeated prefix cheap.

## When not to build an agent

Use a single model call or a fixed workflow unless the task is multi-step and hard to specify, is worth the extra
cost and latency, is something the model does well, and has errors you can catch (tests, review, rollback).

## To write
- A worked token estimate for a 20-turn coding session.
- A diagram of one turn with a tool call.
