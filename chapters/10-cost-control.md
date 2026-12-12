# 10. Cost control

**Status:** Outline · **Goal:** the reader can measure and reduce cost per finished task.

## Levers (verify in the docs)
- Prompt caching (stable prefixes), effort levels, model choice per agent role (cheaper models for reading-heavy
  workers), token/task budgets, `max_turns` / `max_budget_usd` in the SDK, compaction.
- Measure: `/usage`, OTel `claude_code.cost.usage`, the SDK result message, the Console and the Analytics API.
- Judge cost per completed task, not per request.

## To write
- A before/after example of one lever.
- The cost of delegation (Chapter 4) and of forks (Chapter 3).
