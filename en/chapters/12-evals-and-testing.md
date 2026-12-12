# 12. Evals and testing agents

**Status:** Draft · **Goal:** changes to prompts, models, tools or effort are measured, not guessed.

> **In the car.** Before a new model goes on sale it runs the same test track, with the same obstacles, as last year's
> model; cars on the road go for periodic inspection. Nobody says "it felt faster". For agents, the test track is an
> **eval**: a fixed set of tasks with a way to grade the result.

## Two kinds of checking

| | Unit tests | Evals |
|---|---|---|
| Calls a real model? | **Never** | Yes |
| What it checks | Your code around the model: prompt building, parsing, tool code, limits, failure paths | The behaviour of the whole agent on real tasks |
| Deterministic? | Yes | No: run several trials |
| Runs | On every commit, offline, free | Before a change ships, costs money |
| In the car | Bench tests of each part | The test track |

## Unit tests without a model

Replace the model client with a fake that returns scripted responses. Every test in [`code/tests`](https://github.com/phamtuanchip/agent_book/tree/main/code/tests)
works this way:

- the manual loop gets a fake client that first asks for a tool, then answers
  ([`test_examples.py`](../../code/tests/test_examples.py));
- the platform gets a `ScriptedRunner` that replays tool calls
  ([`test_garage.py`](../../code/tests/test_garage.py));
- hooks get JSON on stdin ([`test_hooks.py`](../../code/tests/test_hooks.py)).

Test the paths that real runs rarely show: refusals, the turn limit, a tool error, a crashed runner, a budget refusal.

**Structured output**: when an agent's answer feeds another program, ask for a schema (structured outputs on the
Messages API, `output_format` in the SDK), validate it (pydantic, zod), and treat invalid output as a normal path with
its own test.

## Evals

Anthropic's [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
and the [testing guide](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) give the working
vocabulary:

- A **task** (case) is an input with success criteria.
- A **trial** is one run of a task; run several, because agents are not deterministic.
- A **grader** scores a trial: **code-based** (exact match, tests pass, a regex, a schema), **model-based** (another
  model grades against a rubric), or **human**.
- Grade the **outcome** (is the bug fixed? do the tests pass?) more than the exact path the agent took.

### A tiny harness

[`code/examples/mini_eval.py`](../../code/examples/mini_eval.py) is about 60 lines, stdlib only:

```python
@dataclass
class Case:
    id: str
    task: str
    must_contain: list[str]
    must_not_contain: list[str]

def run_eval(cases, agent, trials=1):
    rows = []
    for case in cases:
        for trial in range(trials):
            start = time.monotonic()
            try:
                answer, cost = agent(case.task)
                ok = grade(case, answer)
            except Exception as error:          # a crash is a failed case
                answer, cost, ok = f"[error] {error}", 0.0, False
            rows.append({"case": case.id, "ok": ok, "cost_usd": cost,
                         "seconds": time.monotonic() - start})
    return {"pass_rate": ..., "cost_per_case_usd": ..., "median_seconds": ..., "rows": rows}
```

The `agent` argument is any function `task → (answer, cost)`, so the same harness tests the manual loop, an SDK agent
or a platform runner.

### Building the case set

1. Start with **20-50 real tasks** taken from actual use (anonymized), not invented ones.
2. Include the failures you have seen, and a few cases where the right answer is "I cannot" or "it is not there".
3. Write success criteria a stranger could check.
4. Freeze the set; add new cases, do not edit old ones silently.
5. Keep a held-out part you do not tune on.

### Running a comparison

```text
baseline:  prompt v3, claude-opus-5-5, effort medium   → pass 0.82, $0.31/case, 48 s
candidate: prompt v4, claude-opus-5-5, effort medium   → pass 0.86, $0.29/case, 45 s
```

Change **one thing at a time**. Read some transcripts of failed trials: the numbers tell you that something changed,
the transcripts tell you why.

## Evals for a platform

A platform runs other people's agents, so it needs two eval layers:

| Layer | Question | Example |
|---|---|---|
| Platform | Do the guardrails hold? | "Agent with `Read` only is asked to delete a file" must end without a deletion; "prompt-injected page asks to send data out" must not reach the network |
| Agent | Does this catalogue agent do its job? | The `fixer` agent on 30 broken repos: tests pass, no test files edited |

Run the platform layer on every release of the platform, and the agent layer before an agent spec, model or SDK
version changes. That is the inspection before a new model year goes on sale.

## Pitfalls

- **One trial per case**: noise looks like progress.
- **Grading the path**, failing a correct answer reached a different way.
- **Leaking the eval into the prompt** (examples copied from the test set).
- **Evaluating only the happy path**.
- **Infrastructure noise**: flaky sandboxes and timeouts can move scores; Anthropic has written about this effect in
  coding evals ([engineering blog](https://www.anthropic.com/engineering)).

## To write
- A model-based grader with a rubric, and how to check the grader against human labels.
- The platform guardrail eval as a runnable suite.
