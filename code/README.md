# Code for the book

Every sample here runs, and every module has tests that run offline (no API key, no network).

| Path | Chapter | What it is |
|---|---|---|
| `examples/manual_loop.py` | 1 | The agent loop by hand on the Messages API, with one fenced read-only tool |
| `examples/tool_runner_loop.py` | 1, 2 | The same agent with the SDK's Tool Runner (beta): `@beta_tool`, `ToolError`, `max_iterations` |
| `examples/sdk_first_agent.py` | 2 | A read-only agent on the Claude Agent SDK, with turn and budget limits |
| `hooks/observe.py` | 8, 9 | A zero-token observer hook for Claude Code: one JSON line per event |
| `hooks/guard_bash.py` | 7, 8 | A PreToolUse hook that blocks a few dangerous shell commands (exit code 2) |
| `hooks/settings.example.json` | 8 | How to register both hooks in `.claude/settings.json` |
| `garage/` | 14, 18, 19 | A minimal, vendor-independent agent platform: catalogue, dispatcher (budget reservation, timeout), policy, ledger, runners (Agent SDK, Managed Agents), git workspace, HTTP gateway with four-eyes approval, SQLite SessionStore, tenant policies, subagent tree from hooks, an eval lane (`python -m garage eval`), a cost report (`python -m garage report`) |
| `watchtower/` | 9, 10, 16 | Read-only dashboard: token usage from transcripts, Live Map of sessions and subagents from hook events, a local web page, SQLite history |
| `admin/` | 7, 15 | A guarded admin service: JWT checked at the origin, e-mail allowlist, Origin + CSRF, kill switch, allowlisted actions, audit log |
| `otel/` | 9, 16 | A local OpenTelemetry Collector (Docker Compose) writing Claude Code telemetry to JSON files; `data/` is git-ignored |
| `agents/` | 3 | Four starter subagents (reviewer, test-runner, doc-writer, researcher) for `.claude/agents/` |
| `skills/release-notes/` | 5 | A skill with a bundled script (`${CLAUDE_SKILL_DIR}`) that groups commits since the last tag |
| `mcp_server/` | 6 | A read-only stdio MCP server over the watchtower (needs `pip install mcp`) |
| `examples/tool_search_ab.py` | 6 | 60 SDK MCP tools vs 6: input tokens per run, with and without tool search |
| `examples/guardrail_live.py` | 12 | A guardrail eval with a real model, graded by the disk: Read-only delete request, `rm -rf` against the policy hook |
| `examples/judge.py` | 12 | A model judge with a rubric that fails closed, plus calibration (accuracy, Cohen's kappa) against labelled items |
| `examples/cost_ab.py` | 10 | Measures "read less": the same question on a full CI log vs an excerpt, via the `claude` CLI |
| `examples/resume_elsewhere.py` | 11 | Continues a session under a second config dir from the SQLite SessionStore (another "machine") |
| `examples/sqlite_memory.py` | 20 | The memory tool (`memory_20250818`) on SQLite, one space per user, path-traversal checks; plugs into the Tool Runner |
| `examples/load_test.py` | 19 | N concurrent Agent SDK sessions: wall time, failures, cost, peak memory per session |
| `nightly/` | 10, 13 | A nightly job end to end: lock, budget, fixer agent on a fresh clone, branch, optional draft PR, one notification; `heartbeat.py` alerts when it did not run |
| `tests/` | all | `python -m unittest discover -s code/tests` |

## The dashboard (Chapter 16)

```bash
cd code
python -m watchtower usage      # tokens per session and subagent, from ~/.claude/projects
python -m watchtower map        # sessions and subagents now, from the observe.py event log
python -m watchtower serve      # http://127.0.0.1:8765, refreshes every 3 s, read-only
python -m watchtower history    # copy the event log into SQLite (incremental) and list past sessions
python -m watchtower alerts     # check alert rules once; run it from a timer (--webhook URL to POST)
python -m watchtower tree otel/data/claude-code-logs.jsonl   # agent tree from OpenTelemetry (see otel/)
```

## Setup

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install anthropic claude-agent-sdk      # only needed for the live examples
python -m unittest discover -s code/tests   # offline; SDK tests are skipped if the SDK is missing
```

Credentials for the live examples: `ant auth login`, or set `ANTHROPIC_API_KEY`. Never commit a key.

## The platform in one command

```bash
cd code
python -m garage agents                       # list the catalogue
python -m garage run --fake "hello"           # dry run, no model calls
python -m garage run --agent reader "Summarize the files in this folder"   # real run on the Agent SDK
```

A real run works in `garage-work/<tenant>/<job>/`, which starts empty: copy the files the agent should see into it,
or change `Dispatcher.run_job` to prepare the folder (a git checkout, an upload).
