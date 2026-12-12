# 19. Build it: a minimal agent platform on the Claude Agent SDK

**Status:** Draft · **Goal:** the reader builds, tests and extends a small but complete agent platform, `garage`,
whose core does not depend on any vendor, with the Claude Agent SDK as its first workshop bay.

> **In the car.** We open a small dealership with one showroom shelf, one booking desk, one logbook, one rule book and
> a workshop that, for now, takes one brand of chassis. Everything is small, but every room of Chapter 18 exists, so
> growing the business means enlarging rooms, not adding missing ones.

All code is in [`code/garage`](https://github.com/phamtuanchip/agent_book/tree/main/code/garage), under 500 lines of Python with stdlib only in the core, and tested in
[`code/tests/test_garage.py`](../../code/tests/test_garage.py).

```text
code/garage/
├── contracts.py    AgentSpec, Job, Event, RunResult, Runner      (the platform's own types)
├── catalog.py      load + validate agent specs from agents/*.json (the showroom)
├── policy.py       bash_block_reason + an SDK PreToolUse hook     (the rule book)
├── ledger.py       SQLite: jobs, events, spend                    (the logbook and accounts)
├── dispatcher.py   submit (budget check) + run (bounded slots)    (the booking desk)
├── runners.py      ClaudeSDKRunner, ScriptedRunner                (the workshop bays)
├── __main__.py     python -m garage agents | run                  (a counter to talk to)
└── agents/         reader.json, fixer.json                        (two vehicles)
```

## Step 0: run it

```bash
cd code
python -m unittest discover -s tests            # offline, no key needed
python -m garage agents                         # list the catalogue
python -m garage run --fake "hello"             # a dry run with a scripted bay
```

The dry run prints the events of one job:

```text
job.queued     {'agent': 'reader'}
job.started    {'workdir': 'garage-work/demo/60a714909b8e'}
tool.called    {'tool': 'Read'}
job.finished   {'ok': True, 'error': None, 'cost_usd': 0.01, 'turns': 2, 'session_id': None, 'text': 'done'}
status: succeeded  tenant spend: $0.0100
```

With the SDK installed and credentials set (`pip install claude-agent-sdk`, `ANTHROPIC_API_KEY`), drop `--fake` to run
a real agent. The job's working folder starts empty; put files there first, or extend `run_job` (Step 7).

## Step 1: the contracts (vendor-free)

[`contracts.py`](../../code/garage/contracts.py) defines the types from Chapter 18. The test of independence is simple:
`grep -n claude_agent_sdk code/garage/*.py` finds it **only** in `runners.py`.

## Step 2: the showroom (catalogue)

An agent is a JSON file. The `reader`:

```json
{
  "name": "reader",
  "description": "Reads files in its working folder and answers questions about them. Never edits.",
  "prompt": "You answer questions about the files in your working folder. Read before you answer, quote file names, and say so when something is not there.",
  "tools": ["Read", "Glob", "Grep"],
  "max_turns": 15,
  "max_budget_usd": 0.5,
  "effort": "low"
}
```

[`catalog.py`](../../code/garage/catalog.py) refuses at load time anything the platform cannot govern: a bad name, an
unknown tool, an effort level that does not exist, a budget or turn limit out of range, a duplicate name. Validation at
the showroom is cheaper than an incident in the workshop.

## Step 3: the rule book (policy)

[`policy.py`](../../code/garage/policy.py) keeps the rule as a plain function, `bash_block_reason(command)`, testable
without any SDK, and wraps it in the SDK's PreToolUse hook shape:

```python
def make_pre_tool_use_hook(emit):
    async def pre_tool_use(input_data, tool_use_id, context):
        tool = input_data.get("tool_name", "")
        command = input_data.get("tool_input", {}).get("command", "")
        reason = bash_block_reason(command) if tool == "Bash" else None
        if reason:
            emit("tool.blocked", {"tool": tool, "reason": reason})
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                           "permissionDecision": "deny",
                                           "permissionDecisionReason": f"Blocked by platform policy: {reason}"}}
        emit("tool.called", {"tool": tool})
        return {}
    return pre_tool_use
```

The hook does double duty: brake and trip recorder. Every tool call becomes an event in the ledger.

## Step 4: the logbook (ledger)

[`ledger.py`](../../code/garage/ledger.py) is three SQLite tables: `jobs`, `events` (append-only), `spend`. It answers
the questions of Chapters 9, 10 and 14: what happened in job X, in which order; how much has tenant Y spent.

For production, keep the same interface and move to PostgreSQL, or to an event stream plus a database.

## Step 5: the booking desk (dispatcher)

[`dispatcher.py`](../../code/garage/dispatcher.py) has two jobs:

```python
def submit(self, tenant, agent, prompt):
    spec = self.catalog.get(agent)
    if self.ledger.spent(tenant) + spec.max_budget_usd > self.tenant_budget_usd:
        raise BudgetExceeded(...)           # refuse the trip before it starts
    job = self.ledger.create_job(tenant, agent, prompt)
    self.ledger.add_event(job.id, "job.queued", {"agent": agent})
    return job

async def run_job(self, job):
    workdir = self.workroot / job.tenant / job.id      # one folder per job
    async with self.slots:                              # bounded concurrency
        ...
        result = await self.runner.run(spec, job.prompt, str(workdir), emit)
        # record cost + status; a crashing runner marks the job failed, the desk keeps working
```

The budget check uses the **worst case** (`max_budget_usd` of the spec), so a tenant cannot start more trips than it
can pay for.

## Step 6: the first workshop bay (Claude Agent SDK)

[`runners.py`](../../code/garage/runners.py) turns an `AgentSpec` into SDK options, applying the safe default from
Chapter 7 and the multi-tenant switches from the hosting guide:

```python
ClaudeAgentOptions(
    system_prompt=spec.prompt,
    model=spec.model,
    tools=list(spec.tools),              # the only built-ins this agent can see
    allowed_tools=list(spec.tools),      # and they run without a prompt
    permission_mode="dontAsk",           # nobody is there to approve: deny the rest
    cwd=workdir,                         # one folder per job
    setting_sources=[],                  # no CLAUDE.md or settings from the host
    env={"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},
    max_turns=spec.max_turns,
    max_budget_usd=spec.max_budget_usd,
    effort=spec.effort,
    hooks={"PreToolUse": [HookMatcher(hooks=[make_pre_tool_use_hook(emit)])]},
)
```

It then iterates `query(...)`, keeps the `ResultMessage`, and maps it to a `RunResult`. Because a single-shot `query()`
raises after an error result, the runner keeps the result it already received and only reports a process failure when
no result arrived.

`ScriptedRunner` implements the same contract without a model. It is how the dispatcher, policy and ledger are tested,
and how you demo the platform without spending money.

## Step 7: exercises to grow it

Each exercise adds one room from Chapter 18. Write the test first.

| # | Exercise | Chapter |
|---|---|---|
| 1 | **Prepare the workdir**: clone a repository for the tenant at a new branch before the run; push the branch after | 11, 13 |
| 2 | **Wall-clock timeout**: wrap `runner.run` in `asyncio.wait_for`; record `job.timeout` | 11 |
| 3 | **HTTP gateway**: `POST /jobs`, `GET /jobs/{id}`, `GET /jobs/{id}/events` (stdlib `http.server` or a framework); tenant from an auth header set by an identity proxy | 18 |
| 4 | **Container per job**: run the SDK inside a container with an egress proxy; pass secrets through the proxy, not `env` | 7 |
| 5 | **Session store**: add a `SessionStore` so a job can resume on another worker | 11 |
| 6 | **Approval**: a `fixer` result becomes a draft; `POST /jobs/{id}/approve` performs the merge | 14 |
| 7 | **Live tree**: emit `SubagentStart`/`SubagentStop` events and draw the agent tree | 9, 16 |
| 8 | **Eval lane**: run `mini_eval` against each catalogue agent in CI | 12 |
| 9 | **Second bay**: a `ManagedAgentsRunner` or another vendor's runner; choose per spec with a `runner` field | 2, 17, 18 |
| 10 | **Per-tenant policy**: rules loaded per tenant (e.g. "no Bash at all") | 7, 14 |

## Step 8: from garage to production

```text
[ ] Gateway behind your identity provider; tenant bound from the token
[ ] Catalogue in git, reviewed; job records the spec version
[ ] Runners in containers: CPU/RAM limits, ephemeral disk, egress allowlist, no secrets inside
[ ] Policy hook + minimal tools + dontAsk; approvals for irreversible actions
[ ] Ledger in a managed database; events append-only; retention set
[ ] Transcripts in a SessionStore; artifacts in git or object storage
[ ] OpenTelemetry to a collector; alerts from Chapter 9
[ ] Budgets per job, per tenant, global; concurrency limits; rate-limit backoff
[ ] Guardrail evals and agent evals in CI; SDK and model versions pinned
[ ] Kill switch: stop the dispatcher and all running sessions
[ ] Terms, branding and data-handling reviewed (Chapters 2, 14)
```

## What you have learned by building it

- An agent platform is mostly **ordinary software**: queues, databases, auth, containers, tests. The model and the
  harness are bought parts.
- The parts that make it **yours** (contracts, catalogue, policy, ledger) are small and testable without a model.
- The **Claude Agent SDK** gives you a full harness in one class; everything Claude-specific stays in one adapter.
- **Independence** is a property you test: grep for vendor imports, run the suite with a fake runner, and keep an exit
  plan.

## To write
- Exercise solutions as separate branches, each with its tests.
- A load test: how many concurrent SDK sessions one host holds, measured.
