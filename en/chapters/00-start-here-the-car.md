# 0. Start here: an AI agent explained as a car

**Status:** Draft · **Goal:** a reader who has never heard the words "AI agent" can explain what one is, name its parts,
and see where every later chapter fits.

> **Reader outcome:** after this chapter you can draw the car map below from memory, and you know which of three
> businesses (driver, dealership, manufacturer) each chapter of the book is about.

## Why a car?

An AI agent has many moving parts with unfamiliar names: model, harness, context window, tool call, hook, subagent,
MCP. Most people already know how a car works, how a dealership looks after its customers, and what a car
manufacturer does. This book uses that picture everywhere. Each chapter opens with a short **"In the car"** box, then
gives the real thing: a definition, a working example, and the pitfalls.

The analogy is a map, not the territory. Where it breaks, the chapter says so.

## Five words you need first

| Word | Plain meaning | In the car |
|---|---|---|
| **Model** (LLM, large language model) | A program trained on a lot of text. Give it text, it writes the most useful next text. Claude is a family of models made by Anthropic. | The **driver**: sees, thinks, decides. A driver without a car goes nowhere. |
| **Prompt** | The text you send to the model: instructions, a question, documents. | The **trip request**: where to go and how. |
| **Token** | The unit the model reads and writes, roughly three quarters of an English word. Models are billed per token. | **Fuel**. Every kilometre burns some; the bill comes from the pump. |
| **Context window** | Everything the model can see at once: instructions, the conversation so far, tool results. It has a maximum size. | The driver's **field of view and short-term memory**: windscreen, mirrors, and what happened in the last few kilometres. |
| **Tool** | A function the model may ask to run: read a file, run a command, search the web, call an API. | The **controls and accessories**: steering wheel, pedals, wipers, GPS, a trailer hitch. |

A model on its own can only answer in text: a driver sitting in a parked car, describing the route. It becomes an
**agent** when a program lets it act and see the result of its actions, again and again, until a goal is reached.

## One sentence

> **An AI agent is a model in a loop with tools: it looks at the situation, decides on an action, a program carries the
> action out, and the model looks at the new situation, until the job is done.**

That loop is Chapter 1. In the car: look at the road, turn the wheel, look again. Nobody plans every metre of a drive
in advance; the driver reacts to what the road shows.

## The car map

This table is the backbone of the book. Every later chapter refers back to it.

### Level 1: driving one car (one agent doing one job)

| Agent concept | In the car | Chapter |
|---|---|---|
| You, the user | The owner who says where to go | 1 |
| Task / prompt | The destination and the trip request | 1 |
| Model (Claude) | The driver | 1 |
| **Harness** (Claude Code, the Agent SDK) | The **engine and drivetrain**: turns the driver's decisions into motion, and feeds back what happened | 2 |
| Agent loop, one turn | One cycle of look → decide → act | 1 |
| Tool call / tool result | Pressing a pedal / what the driver sees after pressing it | 1, 6 |
| Agent definition (prompt + tools + model) | The vehicle spec: which car, which equipment, which driver | 3 |
| System prompt, CLAUDE.md | The driver's handbook and the house rules kept in the glovebox | 5 |
| Skill | A specialist manual taken out of the glovebox only when needed (snow chains, towing) | 5, 6 |
| Memory | The logbook kept between trips | 5 |
| Compaction | Writing a short summary of the trip so far so the driver can keep going without remembering every turn | 5 |
| Prompt caching | A season pass on a road you drive every day: the same stretch costs much less | 5, 10 |
| MCP (Model Context Protocol) | A **standard socket** (like a standard charging plug): any accessory built to the standard fits any car that has it | 6 |
| Plugin | An accessory kit from the catalogue: roof box, mounting parts and manual in one box | 6 |
| Permissions, permission modes | Who may drive and what needs the owner's OK: valet key vs full key | 7 |
| Sandbox | A fenced test yard: the car can do anything inside, nothing outside | 7 |
| Guardrails (all layers) | Brakes, seat belts, speed limiter, lane assist, road barriers, traffic law | 7 |
| Hooks | Sensors and interlocks wired into the car: "won't start without a seat belt", the event recorder | 8 |
| Transcript | The dashcam recording | 8, 9 |
| **OpenTelemetry (OTel)** | The **standard diagnostic port (OBD-II) and signal wiring**: every car exports data in one format, any reader can plug in. It is the wiring, not the screen | 9 |
| Observability, dashboard | The instrument panel (speed, fuel, warning lights) and, for many cars, fleet tracking | 9 |
| Cost | The fuel bill | 10 |
| Reliability | Maintenance, a spare tyre, roadside assistance, and saving the route so a breakdown loses nothing | 11 |
| Evals | The test track and the periodic inspection | 12 |
| Session | One trip | 2, 11 |

### Level 2: many cars and the people who serve drivers (a fleet and a dealership)

| Agent concept | In the car world | Chapter |
|---|---|---|
| Subagent | A second car sent on an errand that reports back by phone | 4 |
| Fresh subagent vs fork | A courier handed a written note vs a co-driver who rode along and heard everything | 3, 4 |
| Orchestrator / agent pool | The fleet dispatcher of a taxi company | 4, 18 |
| Background and cloud agents, schedules | Cars driving overnight deliveries while the owner sleeps | 13 |
| Git worktree | A separate garage bay or lane so two cars never collide | 13 |
| Human in the loop | The owner signs before anything irreversible: selling the car, crossing a border | 14 |
| Governance | Licences, registration, insurance, company fleet policy | 14 |
| **Your agent platform** | **The dealership**: showroom, sales desk, registration office, service centre and fleet desk | 18, 19 |
| End users of your platform | The dealership's customers | 18 |
| Tenants | Separate customer accounts, each with its own cars, keys and bills | 18, 19 |

### Level 3: the manufacturer

| Agent concept | In the car world | Chapter |
|---|---|---|
| **Anthropic** | The **manufacturer** (hãng sản xuất): designs the engines, builds reference cars, writes the official manuals, issues recalls | 2, 17 |
| Claude models (Fable, Opus, Sonnet, Haiku) | Engine and driver lines from the factory: from the flagship to the economical runabout | 10 |
| Model versions and retirements | Model years, recalls, end of parts supply | 11, 18 |
| Messages API | Buying an **engine only**: you build the rest of the car | 1, 2 |
| Tool Runner (in the `anthropic` SDK) | An engine with a gearbox: still no body, seats or controls | 2 |
| **Claude Agent SDK** | A complete **rolling chassis** (engine, gearbox, brakes, controls, wiring) that you put your own body on | 2, 19 |
| Claude Code | The manufacturer's own **finished car**, which you drive yourself | 2 |
| Managed Agents (beta) | The manufacturer's **leasing and chauffeur service**: they own, fuel and maintain the car; you book trips | 2, 13 |
| Other vendors' agents (OpenAI, GitHub, Google) | Other manufacturers | 17 |
| An **independent** platform | A **multi-brand dealer**: sells and services cars with engines from more than one factory, and owns the customer relationship | 18 |

![High-level design: manufacturer, dealership, driver's seat](../../assets/agent-architecture-en.png)

The picture is a **layered view**: customers (channels), the dealership (your platform), the driver's seat (the agent
runtime) and the manufacturer (providers). Each layer talks only to the one next to it, through a named interface. The
detailed design of the dealership is in [Chapter 18](18-agent-platform-architecture.md).

### One-page print

The whole map on one page, to print and pin by the desk: three columns (driving, dealership, manufacturer), one line per
concept with its chapter, and four shared rules at the bottom.

![The car map: AI agents on one page](../../assets/car-map-en.png)

To print: open [`assets/car-map.html`](../../assets/car-map.html) in a browser (add `?lang=en` to the address for
English), Print (Ctrl+P), landscape, "fit to page".

## The three businesses, and why the book follows them

1. **The driver's seat (Chapters 1-12).** One agent doing one job well: the loop, the harness, tools, context, safety,
   instruments, cost, reliability, testing. You need all of it before you can run anything for other people.
2. **The fleet and the dealership (Chapters 13, 14, 18, 19).** Many agents, running without you watching, for many
   users, with policies, budgets and audit. This is what an **agent platform** is: the dealership that sells trips,
   registers cars, services them and answers for them.
3. **The manufacturer's catalogue (Chapters 2, 17).** What the factory already sells, so you know what to buy and what
   to build. A dealer who rebuilds engines by hand goes bankrupt; a dealer who owns nothing but a brochure has no
   business either.

The goal of the book is the second business: **by the end you can design and build an independent agent platform**,
using Claude's Agent SDK as the chassis, while keeping your own contracts, records and customers, so that changing or
adding a manufacturer later is a matter of one adapter, not a rebuild.

## A first look at a real loop

Here is the whole idea in 25 lines of Python. Claude is the driver; this code is the engine. It is explained line by
line in Chapter 1, and the full runnable version with tests is [`code/examples/manual_loop.py`](../../code/examples/manual_loop.py).

```python
messages = [{"role": "user", "content": task}]            # the trip request
for turn in range(MAX_TURNS):                              # speed limiter
    response = client.beta.messages.create(                # the driver looks and decides
        model="claude-opus-5-5", max_tokens=16000,
        tools=TOOLS, messages=messages,
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
    )
    messages.append({"role": "assistant", "content": response.content})
    if response.stop_reason != "tool_use":                 # trip over
        break
    results = [run_tool(b) for b in response.content if b.type == "tool_use"]  # the engine acts
    messages.append({"role": "user", "content": results})  # the driver sees the result
```

## Where the analogy breaks

- **A driver remembers; a model does not.** Between calls, the model keeps nothing. Everything it "remembers" is text
  the harness sends again (Chapter 5). The car equivalent would be a driver with no memory who rereads the logbook at
  every junction.
- **Fuel is charged for what the driver reads, not only for distance.** Every turn re-sends the whole context, so a
  long trip gets more expensive per kilometre (Chapter 10).
- **The driver can be tricked by road signs.** Text inside a web page or a document can look like an instruction.
  This is *prompt injection* (Chapter 7). Real drivers rarely obey a sign that says "ignore your employer".
- **Many identical drivers can be hired instantly.** Spawning ten agents takes seconds, which makes fleets cheap to
  start and easy to over-spend (Chapter 4).

## How to read this book

- New to all of it: read 0 → 1 → 2 → 3 → 6 → 7, run the examples, then continue in order.
- You already use Claude Code: skim 0-3, read 5-12, then 18-19.
- You are planning a platform: read 0, 2, 7, 9, 14, 18, 19, and keep 17 for vendor choices.

The code in [`code/`](../../code/README.md) runs and has tests. Product facts link to official sources in
[Appendix B](appendix-b-sources.md); the Vietnamese terms are in the [Glossary](appendix-a-glossary.md).

## To write
- A version of the car map for non-engineers (managers, legal): fewer terms, more "questions to ask the engineers".
