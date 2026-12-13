# 1. What an agent is: the loop

**Status:** Draft · **Goal:** the reader can explain an agent in one sentence, read a working loop line by line, and
estimate what a run costs.

> **In the car.** The driver looks at the road, decides, presses a pedal or turns the wheel, and looks again. The car
> does the moving; the driver only decides. A trip is many of these short cycles, and it ends when the destination is
> reached, or when someone pulls over because the fuel, the time or the patience ran out.

## The loop

1. The **context** (system prompt + task + history so far) is sent to the model.
2. The model replies with text, or with one or more **tool calls** ("read this file", "run `npm test`").
3. The **harness** runs those tools after its permission checks and appends the results to the context.
4. Repeat until the model answers without calling a tool, or a limit stops the loop.

The model only thinks and proposes; the harness is what acts. That split is the most important idea in the book:
everything about safety, cost and observability happens in the harness, because that is where actions happen.

Anthropic's own definition draws the line the same way: **workflows** are systems where models and tools follow
predefined code paths; **agents** are systems where the model directs its own process and tool use
([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)).

## One turn, step by step

What crosses the wire in one turn of the Messages API ([tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)):

```text
YOU → API   system: "You answer questions about a project…"
            tools:  [list_files(folder)]
            messages: [user: "Which Markdown files are in chapters/?"]

API → YOU   stop_reason: "tool_use"
            content: [tool_use id=t1 name=list_files input={"folder": "chapters"}]

YOU         run list_files("chapters")  →  "chapters/00-start-here-the-car.md\n…"

YOU → API   same system and tools, messages + [assistant: tool_use t1] + [user: tool_result t1 "…"]

API → YOU   stop_reason: "end_turn"
            content: [text "There are 21 Markdown files: …"]
```

![One agent turn with a tool call, over time](../../assets/agent-turn-en.png)

Notice three things:

- **The whole conversation is sent every time.** The model keeps no state between calls; the harness keeps it.
- **The model never runs anything.** It returns a structured request; your code decides whether to run it.
- **`stop_reason` drives the loop.** `tool_use` means "run these and come back"; `end_turn` means "done". Other values
  you must handle: `max_tokens` (the answer was cut off), `pause_turn` (a server-side tool paused; send the history back
  to continue) and `refusal` (the model declined on safety grounds).

## A complete loop you can run

[`code/examples/manual_loop.py`](../../code/examples/manual_loop.py) is a full agent in about 100 lines, with one read-only
tool, a fence that stops it from leaving the project folder, and a turn limit. Its core:

```python
def run_agent(client, task, root, max_turns=MAX_TURNS):
    messages = [{"role": "user", "content": task}]
    for _turn in range(max_turns):
        response = client.beta.messages.create(
            model=MODEL, max_tokens=16000, system=SYSTEM, tools=TOOLS, messages=messages,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        )
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason == "tool_use":
            results = []
            for block in response.content:
                if block.type == "tool_use":
                    text, is_error = list_files(root, block.input.get("folder", ""))
                    results.append({"type": "tool_result", "tool_use_id": block.id,
                                    "content": text, "is_error": is_error})
            messages.append({"role": "user", "content": results})
            continue
        if response.stop_reason == "pause_turn":
            continue
        if response.stop_reason == "refusal":
            return "[the model declined this request]"
        return "".join(b.text for b in response.content if b.type == "text")
    return f"[stopped: reached {max_turns} turns]"
```

Details that matter, each taken from the official docs:

- Append the **whole** `response.content`, not just its text: it contains the tool calls (and, on current models,
  thinking blocks) the next request must carry.
- Each `tool_result` carries the `tool_use_id` of the call it answers. Results of one turn go back together in **one**
  user message.
- A failed tool is reported with `is_error: true`, not dropped. The model can then try something else.
- `fallbacks="default"` (beta header `server-side-fallback-2026-07-01`) lets the API retry a refused request on a
  fallback model inside the same call. Remove both lines if you do not want that.
- `strict: true` on the tool makes the model's arguments match the schema exactly.

Run it:

```bash
pip install anthropic
ant auth login          # or set ANTHROPIC_API_KEY
python code/examples/manual_loop.py "Which Markdown files are in chapters/?"
```

The tests in [`code/tests/test_examples.py`](../../code/tests/test_examples.py) replace the API client with a fake, so
they run offline: `python -m unittest discover -s code/tests`.

## Cost model: fuel per kilometre grows with the trip

Every turn bills **all input tokens** (the full context) plus **output tokens**. The context grows with each tool
result, so later turns cost more than early ones.

A worked estimate for a 20-turn coding session (illustrative numbers, check current
[pricing](https://platform.claude.com/docs/en/about-claude/pricing) before you rely on them):

| | Tokens |
|---|---|
| System prompt + tool definitions (the stable prefix) | 12,000 |
| Task | 300 |
| Average new content per turn (tool result + model output) | 2,500 |
| Context on turn *n* | 12,300 + 2,500 × (*n* − 1) |
| Input summed over 20 turns | 20 × 12,300 + 2,500 × (0 + 1 + … + 19) = 246,000 + 475,000 = **721,000** |
| Output over 20 turns (≈ 400 per turn) | **8,000** |

Without caching, input dominates the bill. With **prompt caching**
([docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)), the repeated prefix of each request is
read from cache at a fraction of the normal input price, so most of those 721,000 tokens become cheap. Harnesses such
as Claude Code and the Agent SDK cache automatically; a hand-written loop must place cache breakpoints itself
(Chapter 10).

Rules of thumb:

- The bill is driven by **how much the agent reads**, not by how much it writes.
- A huge log or file read once stays in the context for every later turn. Read less, or delegate the reading to a
  subagent that returns a summary (Chapter 4).
- Judge cost **per finished task**, not per request: a cheaper turn that needs three retries is not cheaper.

## When not to build an agent

An agent is the most expensive and least predictable way to use a model. Anthropic suggests starting with the
simplest thing that works ([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)):

| Need | Use |
|---|---|
| Classify, extract, summarize, answer one question | One model call |
| Several known steps in a known order | A **workflow**: your code calls the model at each step |
| Steps you cannot list in advance, decided as you go | An **agent** |

Build an agent only if all four are true: the task is multi-step and hard to specify in advance; the result is worth
the extra cost and time; the model is good at this kind of task; and mistakes can be caught and undone (tests, review,
rollback).

In the car: you do not hire a chauffeur to move your car three metres out of the garage.

## Pitfalls

- **No turn limit.** An open-ended task ("improve this codebase") can loop for a long time. Always cap turns and spend.
- **Dropping tool calls from the history.** The next request then fails or the model loses track.
- **Trusting tool input.** The model chooses the arguments. Validate them as you would validate a web form
  (the `list_files` fence above).
- **Hiding errors.** Return them as tool results with `is_error: true`; the model can usually recover.

## To write
- The same loop with the Tool Runner, for comparison with Chapter 2.
