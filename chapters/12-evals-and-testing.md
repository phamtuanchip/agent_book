# 12. Evals and testing agents

**Status:** Outline · **Goal:** changes to prompts, models or tools are measured, not guessed.

- Unit tests never call a real model: mock the client and test prompt building, parsing, validation and failure paths.
- Evals: a fixed, anonymized sample; run before and after a change; compare quality, latency and cost.
- Validate structured output (pydantic / zod) and treat invalid output as a normal path.

## To write
- A small eval harness example.
