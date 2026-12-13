# 16. Practice project: ai-orchestration, an agent dashboard you build yourself

**Status:** Draft (labs 1-5 and 8 have code and tests; the other labs are exercises) · **Goal:** understand how Claude
agents really work by building the instrument panel that watches them.

> **In the car.** The fastest way to understand a car is to build its instrument cluster yourself: you have to learn
> what each sensor reports, when the engine is idling, where the fuel goes. Here you build the dashboard (and later a
> small dispatch desk) for your own Claude agents. Lab 1 fits the **sensors**
> ([`code/hooks/observe.py`](../../code/hooks/observe.py)). Lab 2 reads the **fuel gauge** from the trip log. Lab 3
> builds the **dashboard** (the Live Map). Lab 4 adds a **black box** that keeps history. Lab 11 turns the dashboard
> into a **dispatch desk** with the platform from [Chapter 19](19-build-a-minimal-platform.md).

## Why this project

Reading the docs helps you understand agents; building a monitoring screen shows you how they behave: when a session is
waiting for you, how subagents start and finish, where the tokens go, what hooks and transcripts contain, and how
fragile delegated work can be.

**ai-orchestration** is the project's name; the code is the [`code/watchtower`](../../code/watchtower) package. It uses
only the Python standard library, needs no API key, calls no model, and is **read-only**: it never drives an agent. Each
lab maps to a chapter of the book.

| Lab | Build | You learn (chapters) | Code |
|---|---|---|---|
| 1 | An observer hook that writes `session id + agent id + event + time` to a local log | Hooks, the lifecycle, zero-token observation (8) | `hooks/observe.py` |
| 2 | Read session transcripts → tokens per session and per subagent | The agent loop and its cost (1, 10) | `watchtower/transcripts.py` |
| 3 | A projector → **Live Map**: the state of every session and subagent, in the terminal and on a web page | Agent types, the subagent lifecycle (3, 4) | `watchtower/projector.py`, `server.py` |
| 4 | History in SQLite, loaded incrementally, with tests | Durability, reliability (11, 12) | `watchtower/store.py` |
| 5 | Alerts: a stuck session, a long wait, a session over budget | What deserves an alert (9, 10) | `watchtower/alerts.py` |
| 6 | Put it online behind an identity proxy, as a phone PWA | Guardrails at the environment layer (7) | Exercise |
| 7 | Compare with the official screens: agent view, `/usage`, Remote Control, OpenTelemetry | What the maker already ships (9, 13) | Exercise |
| 8 | The nested agent tree parent → child → grandchild from OpenTelemetry | Multi-agent trees (4, 9) | `watchtower/tree.py`, `code/otel/` |
| 9 | An Admin tab: privileged, audited actions | Security design for powerful tools (7, 15) | Exercise |
| 10 | UI plugins: add or remove tabs in a sandboxed iframe | Extension and isolation (6, 7) | Exercise |
| 11 | An agent runner: start, budget and stop agents from the dashboard | Harnesses and dispatchers (2, 4, 10, 19) | Uses `code/garage` |

Setup (once):

```bash
git clone https://github.com/phamtuanchip/agent_book && cd agent_book/code
python3 -m unittest discover -s tests     # offline, no key needed
```

## Lab 1. Fit the sensors: an observer hook

**Idea.** Claude Code runs a command of yours at every lifecycle event and passes the event on stdin as JSON [1]. That
command runs **outside** the model, so it costs no tokens at all. `observe.py` writes one JSON line per event to
`~/.agent-events.jsonl` (or the file in `AGENT_EVENTS_LOG`), then exits with code 0 whatever happens: a broken sensor
must not stall the engine.

**Register the hook.** Copy the `hooks` section of [`code/hooks/settings.example.json`](../../code/hooks/settings.example.json)
into your project's `.claude/settings.json`. The example registers `observe.py` for nine events:

| Event | When | The Live Map uses it to |
|---|---|---|
| `SessionStart` | A session opens or resumes | Record the working directory (`cwd`) |
| `UserPromptSubmit` | You send a request | Switch to **running** |
| `PreToolUse`, `PostToolUse` | Before and after each tool call | Count tools, remember the last one |
| `Notification` | Claude Code needs you (`permission_prompt`…) or is idle (`idle_prompt`) | **Waiting for you** / **idle** |
| `SubagentStart`, `SubagentStop` | A subagent starts, finishes | Draw the subagent under its session |
| `Stop` | A response turn ends | **Idle** |
| `SessionEnd` | The session closes | **Ended** |

**Try it without Claude Code.** A hook is just a program that reads stdin, so you can feed it events yourself:

```bash
export AGENT_EVENTS_LOG=/tmp/events.jsonl
echo '{"session_id":"7f3a9c21-demo","hook_event_name":"UserPromptSubmit","prompt":"Find and fix the failing test"}' \
  | python3 hooks/observe.py
echo '{"session_id":"7f3a9c21-demo","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"a.py"}}' \
  | python3 hooks/observe.py
cat /tmp/events.jsonl
```

```text
{"ts": 1797125273.782, "session_id": "7f3a9c21-demo", "hook_event_name": "UserPromptSubmit"}
{"ts": 1797125274.031, "session_id": "7f3a9c21-demo", "hook_event_name": "PreToolUse", "tool_name": "Read"}
```

Notice what is **not** in the log: the prompt, the file path, the command. `observe.py` keeps only the fields listed in
`KEEP` (ids, event name, tool name, notification type, `cwd`). That is a design decision: observation logs usually live
longer and are read by more people than the original data, so they must not hold secrets
([Chapter 7](07-guardrails-and-security.md)).

**What you learn.** A hook is an "external sensor": cheap and reliable, but it sees only what the event carries. For
example, hook events do not say which subagent started which; for the full tree you need OpenTelemetry (Lab 8).

**Exercises.**
1. Add `permission_mode` to `KEEP` and show it on the Live Map. Check in the hooks reference [1] that the field exists.
2. Run the hook on a slow machine and time each call (`time`). Why must an observer hook be fast and never block?

## Lab 2. The fuel gauge: tokens per session and per subagent

**Idea.** Claude Code stores each session as a JSONL file in `~/.claude/projects/<project>/<session_id>.jsonl`; each
subagent's transcript is in the subfolder `<session_id>/subagents/agent-<agent_id>.jsonl` (the `SubagentStop` event
gives this path in `agent_transcript_path` [1]). Every model response carries a `usage` block, exactly as in the Messages
API: `input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens` [2].

```bash
python3 -m watchtower usage
```

```text
-home-user-agent-book
  0478ff88  msgs  165  read 42,791,680  (cache hit  97%)  wrote  275,365  subagents 0
```

That line is a real measurement of the very session that wrote this chapter (in Vietnamese): 165 model responses, the
model "read" almost 43 million tokens in total, but 97% of that was read from the cache, which is far cheaper than fresh
input ([Chapter 10](10-cost-control.md)). That is why a long agent session still has an acceptable cost: the loop sends
the whole conversation again every turn, and prompt caching turns the repeated part into "cheap fuel".

**The trap met while writing this lab.** A response with several content blocks (text, tool calls) is written as
**several lines** in the transcript, and each line repeats the same `message.id` and the same `usage`. Summing every
line counts twice or three times. `transcripts.py` counts each `message.id` once; this session's transcript had 317
assistant lines but only 159 distinct messages.

**Reading an unpublished format.** The transcript is Claude Code's internal file format, not an API with a promise. So
the code reads it defensively: it skips broken lines, relies on a few fields only, and has tests with synthetic data.
When you need official numbers for a whole organisation, use OpenTelemetry or `/usage` [3][4].

**Exercises.**
1. Multiply the tokens by the price table of the model you use ([Chapter 20](20-claude-ecosystem-map.md)) to get the
   money per session. Remember that cache reads and cache writes have their own prices.
2. Find your session with the lowest cache hit rate. What in the way you worked broke the cache (changing the system
   prompt, switching models midway, turning tools on and off)?

## Lab 3. The dashboard: the Live Map

**Idea.** An event log is a stream; a person needs a **state**. The projector
[`watchtower/projector.py`](../../code/watchtower/projector.py) reads the events in time order and "folds" them into a
picture of now: which state each session is in, which subagents it has. This is event sourcing in miniature: store the
events, compute the state when needed.

A session's state machine:

| Event | New state |
|---|---|
| `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `SubagentStart` | `running` |
| `Notification` with `permission_prompt`, `elicitation_dialog`, `elicitation_url_dialog`, `agent_needs_input` | `waiting` (for you) |
| `Notification` with `idle_prompt`, or `Stop` | `idle` |
| `SessionEnd` | `ended`; every subagent becomes `done` |
| `SessionStart` after `ended` | `idle` (resumed) |

One more flag: a session in `running` with no new event for more than 10 minutes is marked **STUCK?**
([Chapter 11](11-reliability.md)). The question mark is deliberate: a long build is as silent as a hung agent.

With a sample log of two sessions (one starts an `Explore` subagent and then stops at a permission prompt, the other is
done):

```bash
python3 -m watchtower map
```

```text
idle     c09e11b4  last 01:27:56  tools 1  /work/book
waiting  7f3a9c21  last 01:27:55  tools 2  /work/my-dashboard
    └ done    Explore  a41be2d0  tools 2
```

Tools called by a subagent count for the subagent, not the session: session `7f3a9c21` called `Read` and `Bash` (2
tools), its subagent called `Grep` and `Glob`. That way you see which work was delegated.

**The web page.** `python3 -m watchtower serve` opens http://127.0.0.1:8765 and refreshes every 3 seconds:

![The watchtower Live Map with sample data: one idle session, one waiting for permission, and a finished Explore subagent](../../assets/watchtower-live-map.png)

The server ([`server.py`](../../code/watchtower/server.py)) has only three `GET` paths: `/` (the page),
`/api/sessions` (the Live Map as JSON) and `/api/usage` (Lab 2). Every `POST` gets `405 read-only`, and the server
listens on `127.0.0.1` only. The dashboard has no button wired to the engine; for buttons, see Labs 9 and 11.

**Exercises.**
1. Add a `compacting` state on the `PreCompact` event [1]. Write the test first.
2. Show the waiting time: how long has a session been in `waiting`? That is the "agent spending a person's time" metric.

## Lab 4. The black box: history in SQLite

**Idea.** The JSONL log is the source of truth: append-only, cheap, hard to break. But asking "how many sessions did I
run this week, which one asked for permission most" of a large file is slow.
[`watchtower/store.py`](../../code/watchtower/store.py) copies the log into SQLite **incrementally**:

- It remembers the byte it read up to (table `cursor`), so a rerun reads only new lines and never stores duplicates.
- A last line without a newline (a hook still writing) is left for next time.
- If the log is shorter than the saved position (truncated or rotated), it reads the new file from the start.

```bash
python3 -m watchtower history
```

```text
13 new events from /tmp/events.jsonl -> ~/.agent-events.db
  c09e11b4  2026-12-13 01:27     0.0 min  prompts   1  tools    1  subagents  0  permission prompts 0
  7f3a9c21  2026-12-13 01:27     0.0 min  prompts   1  tools    2  subagents  1  permission prompts 1
```

Run it again: `0 new events`. And because the `events` table keeps the log's format, `store.events(db)` feeds straight
into `projector.project()` to rebuild the Live Map at any point in time: that is the black box.

**The tests for Labs 1-4** are in [`code/tests/test_watchtower.py`](../../code/tests/test_watchtower.py): tokens counted
without duplicates, the subagent folder, the state machine, the stuck flag, broken lines, incremental loading across a
half-written line and a rotated log, and the server refusing `POST`. All run offline with synthetic data.

**Exercises.**
1. Add a `python3 -m watchtower tools` command listing the most-called tools per week.
2. Cap the size: delete events older than 90 days. Write a test proving the current Live Map is unchanged afterwards.

## Lab 5. Warning lights

**Idea.** A dashboard has dozens of gauges but only a few red lights. [`watchtower/alerts.py`](../../code/watchtower/alerts.py)
has three rules, each leading to a clear action ([Chapter 9](09-observability.md)):

| Rule | When | What you do |
|---|---|---|
| `stuck` | A `running` session with no event for more than 10 minutes | Look at it; maybe stop it |
| `waiting_long` | A session waiting for you for more than 15 minutes | Answer it, or change its permissions so it need not ask |
| `over_budget` | A session's input tokens pass a threshold (20 million by default) | See what it is doing; it may be looping |

Each alert has a **fixed id** (`stuck-<session>`), so the sender (`Notifier`) sends it **once** and stays quiet until the
alert clears; if it comes back, it is sent again. That id is also the only thing a link to the admin page carries
([Chapter 15](15-case-study-admin-console.md)). Run it once a minute from a timer or cron:

```bash
python3 -m watchtower alerts                          # print to the terminal
python3 -m watchtower alerts --webhook https://...    # or POST JSON to a webhook
```

```text
ALERT waiting_long: 7f3a9c21 waiting for you for 543 min
1 active, 1 new
```

**Exercise.** Add a "subagent running too long" rule and a desktop notification channel. Write the test first.

## Lab 8. The agent tree from OpenTelemetry

**Idea.** Hooks do not say which subagent started which. Claude Code's OpenTelemetry events do: a subagent's events
carry `agent_id`, and `parent_agent_id` is the agent that started it (absent when the parent is the main session;
needs Claude Code v2.1.310 or later); `session.id` groups them by session [3].

**Run a local collector.** The [`code/otel`](../../code/otel) folder has `docker-compose.yml` and `collector.yaml`: the
OpenTelemetry Collector (contrib build) receives OTLP on `127.0.0.1:4317/4318` and writes events to a JSON-lines file.

```bash
cd code/otel && docker compose up -d
export CLAUDE_CODE_ENABLE_TELEMETRY=1 OTEL_LOGS_EXPORTER=otlp OTEL_METRICS_EXPORTER=otlp
export OTEL_EXPORTER_OTLP_PROTOCOL=http/json OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
claude -p --model haiku "Use the Agent tool to start one Explore subagent that lists the files in the current folder, then reply with the count only."
cd .. && python3 -m watchtower tree otel/data/claude-code-logs.jsonl
```

The real result when this chapter was written (Claude Code 2.1.346, model Haiku 5.5):

```text
session 1a2b3c4d
  (main)  (16 events)
      a5f0c2e9b17d3e48a Explore  (6 events)
```

In the same run, the 5 `api_request` events (3 from the main session, 2 from the subagent) add up to a `cost_usd` of
**$0.0054**; most of the input tokens were cache reads. This is how to measure cost per agent without reading
transcripts ([Chapter 10](10-cost-control.md)).

**Privacy warning.** Real events contain `user.email`, `user.account_uuid`, `organization.id` and, with the detailed
options on, prompt text too. Keep the collector on `127.0.0.1`, never commit the `data/` folder (the `.gitignore`
already blocks it), and set a retention period.

The lab's test ([`TreeTest`](../../code/tests/test_watchtower.py)) builds a three-level tree (main → planner → coder →
test-runner) from events arriving **out of order**, and a tree whose parent never emitted an event.

## Labs 6, 7, 9, 10, 11: exercises

**Lab 6. Online, safely.** Put `serve` behind an identity proxy (for example a cloud provider's authenticating proxy,
or a mesh-style private network). The server listens only on `127.0.0.1`; the proxy handles authentication and
forwarding. Add a manifest so it installs as a PWA on a phone. Never open a port straight to the Internet
([Chapter 7](07-guardrails-and-security.md)).

**Lab 7. Compare with the factory parts.** Put the Live Map next to Anthropic's own screens: `/usage` and the cost page
[4], the status line [5], Remote Control [6], OpenTelemetry [3], subagents and the agent view [7]. Write down what the
maker already has and what only you need (for example, several machines and several tools in one view). That is the
"build or buy" question of [Chapter 18](18-agent-platform-architecture.md).

**Lab 9. The Admin tab.** A sample solution exists: [`code/admin`](../../code/admin) and
[Chapter 15](15-case-study-admin-console.md). Exercise: wire Lab 5's alerts into the admin's `/alert/<id>`, and add a
new action with its test.

**Lab 10. UI plugins.** Allow tabs to be added from a plugin folder; each tab runs in an `iframe` with the `sandbox`
attribute and receives data only through `postMessage`. You learn how to isolate other people's code
([Chapter 6](06-tools-and-integrations.md)).

**Lab 11. From dashboard to dispatch desk.** Connect the `garage` platform ([Chapter 19](19-build-a-minimal-platform.md)):
the dashboard sends job requests to the dispatcher through a separate API, the dispatcher holds the budget and the
policy and writes the ledger; watchtower only reads the ledger and the logs. Splitting reading and writing into two
services is the biggest lesson of the project.

## Rules to keep while building

- The dashboard observes; it does not run agents (until Lab 11, and then as a separate service).
- Read-only by default, listening on `127.0.0.1` only; anything with actions gets its own process, authentication,
  emergency stop and audit.
- Logs hold ids and names, never prompts, file contents or secrets.
- Read Claude Code's transcripts as a format that can change: defensively, with tests, with a fallback to OpenTelemetry.
- Small commits; every lab ends with tests.
- Use agents to build it, and watch them on the dashboard while you do: the project observes its own construction.

## Pitfalls

- **Counting tokens twice** by summing every transcript line instead of every message once (Lab 2).
- **A hook that slows the agent down**: an observer hook that calls the network, writes to a remote database, or prints
  to stdout. Write a local file and leave heavy work to another process (Lab 4).
- **A hook that kills the agent**: exiting non-zero on unexpected JSON. For `PreToolUse`, exit code 2 means "block the
  tool" [1]; an observer hook must always exit 0.
- **Trusting the STUCK? flag absolutely**: silence does not mean hung. Use it to look, not to kill processes
  automatically.
- **A "run" button on the dashboard** from day one: the attack surface grows before you understand the system.

## Sources

Opened on 2026-12-13.

- [1] Claude Code hooks (events, input fields, exit codes): https://code.claude.com/docs/en/hooks
- [2] Messages API, the `usage` field and prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- [3] Monitoring with OpenTelemetry: https://code.claude.com/docs/en/monitoring-usage
- [4] Costs and `/usage`: https://code.claude.com/docs/en/costs
- [5] Status line: https://code.claude.com/docs/en/statusline
- [6] Remote Control: https://code.claude.com/docs/en/remote-control
- [7] Subagents: https://code.claude.com/docs/en/sub-agents · running agents in parallel: https://code.claude.com/docs/en/agents

## To write
- A week of real use, anonymised: number of sessions, share of time waiting for permission, cache hit rate.
