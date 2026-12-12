# 18. Designing an independent agent platform

**Status:** Draft · **Goal:** the reader can draw the architecture of an agent platform that serves many users, explain
every component with the dealership picture, and keep the platform independent of any single vendor.

> **In the car.** Anthropic is the manufacturer: it builds engines (models) and chassis (the Agent SDK), runs a leasing
> service (Managed Agents) and sells its own car (Claude Code). An **agent platform** is the **dealership**: it has a
> showroom of vehicles, a sales desk that books trips, a registration office, a service centre with workshop bays,
> parts suppliers, a fleet desk with a map of every car, an accounts office, and an inspection lane. An **independent**
> dealership sells and services more than one brand, and the customer's contract is with the dealer.

## What "agent platform" means here

A service that lets **other people** (your users, teams or customers) run agents for their tasks, safely, with limits,
records and a bill, without each of them building a harness. Examples: an internal "agents for every team" service, a
product feature ("fix this failing build"), a support assistant with tools, a research service.

What it is **not**: a new model, or a new harness from scratch. Those are the manufacturer's business. The dealership
buys engines and chassis and adds everything around them.

**Independent** means three things:

1. **Your contracts**: your API, job model, event schema and agent specs do not expose one vendor's types.
2. **Your records**: jobs, events, costs, transcripts and artifacts are stored by you, in open formats.
3. **Replaceable engines**: a new harness or model provider is one adapter, not a rewrite.

Independence does not mean using no vendor. It means you can change your mind.

## The dealership map

| Platform component | Dealership | Responsibility | Built from |
|---|---|---|---|
| **Gateway** (API + UI) | Front desk | Authenticate users, map them to tenants, accept jobs, show results | An identity proxy or OAuth; your web app |
| **Catalogue** | Showroom | Versioned agent specs: prompt, tools, model, limits; skills; who may use which | Files in git (Chapter 14) |
| **Dispatcher** | Sales and booking desk | Validate a job, check budgets and quotas, queue it, choose a bay, retry, cancel | A queue + workers (Chapter 19) |
| **Runners** | Workshop bays | Run one agent on one job in one sandbox through a harness adapter | Agent SDK in containers; Managed Agents; the Messages API |
| **Sandboxes** | The bays' walls | Isolated filesystem, CPU/RAM limits, egress allowlist | Containers, gVisor, Firecracker, a sandbox provider |
| **Tool gateway** | Parts and accessories counter | MCP servers for company systems, with per-tenant authorization | MCP servers (Chapter 6) |
| **Credential proxy** | Key cabinet | Inject secrets into outbound requests; agents never hold them | An egress proxy with secret lookup |
| **Policy engine** | Rule book + interlocks | Tool allowlists, PreToolUse rules, approval requirements, per tenant | Hooks + permission options (Chapters 7, 8) |
| **Ledger** | Logbook and accounts | Jobs, events, costs, budgets, audit | A database + an event log (Chapter 9) |
| **Session and artifact store** | Records room | Transcripts (resume, audit), outputs (patches, reports) | `SessionStore` adapter, object storage, git |
| **Observability** | Fleet map and instrument panel | Live state, traces, metrics, alerts | OpenTelemetry + your dashboard |
| **Eval lane** | Inspection lane | Guardrail and agent evals before release (Chapter 12) | CI jobs |
| **Admin** | Manager's office | Tenants, budgets, kill switch, catalogue approval | Your admin UI |

```text
                    ┌──────────────── Gateway (front desk) ─────────────────┐
 users / apps ────▶ │ auth → tenant → job API / UI / webhooks               │
                    └──────────────┬─────────────────────────▲──────────────┘
                                   │ submit                  │ status, results
                    ┌──────────────▼──────────┐     ┌────────┴────────┐
 catalogue (git) ──▶│ Dispatcher (booking)    │────▶│ Ledger          │◀── dashboards, alerts
                    │ budget · quota · queue  │     │ jobs · events · │
                    └──────────────┬──────────┘     │ costs · audit   │
                                   │ run job        └────────▲────────┘
                ┌──────────────────▼───────────────────┐     │ events
                │ Runner adapters (workshop bays)      │─────┘
                │  ClaudeSDKRunner │ ManagedAgentsRunner │ MessagesRunner │ OtherVendorRunner
                └───────┬─────────────────────┬────────┘
                        │ inside a sandbox    │ tools via MCP, secrets via proxy
                 ┌──────▼──────┐       ┌──────▼──────────────┐
                 │ Agent SDK / │       │ Tool gateway (MCP)  │──▶ company systems
                 │ harness     │       │ Credential proxy    │──▶ internet (allowlist)
                 └──────┬──────┘       └─────────────────────┘
                        ▼
                 model provider API (the manufacturer's engine)
```

### High-level architecture (layered view)

![High-level architecture: channels, platform, agent runtime, providers](../../assets/agent-architecture-en.png)

Four layers, dependencies pointing down only: **channels** → **platform** (what you build) → **agent runtime**
(runners + harness) → **providers**. Each boundary is a named interface: HTTPS/SSE on top, the `Runner` interface in
the middle, Messages API · MCP · OpenTelemetry at the bottom. The platform layer never names a vendor; only runners do.

### Detailed design (component and deployment view)

![Detailed design of an independent agent platform](../../assets/platform-detail-en.png)

The detailed design groups components by **trust zone**, which is also the deployment boundary:

| Zone | Contains | Rule |
|---|---|---|
| **Edge** | Identity provider, API gateway, web UI, notification service | Public, stateless; every request gets its tenant here |
| **Control plane** | Catalogue, policy engine, dispatcher, budgets, admin, eval service | No model calls, no untrusted code; scales horizontally |
| **Worker tier** | Worker process; a **sandbox per job** with runner, harness, hooks, local tools, workspace | Runs untrusted work; holds no secrets; talks to the control plane only via queue and ledger |
| **Egress** | Egress + credential proxy, secrets vault, MCP tool gateway | The only way out; host allowlist; injects credentials |
| **Data tier** | Queue, ledger, session store, artifact store, config store, telemetry backend | Source of truth; backed up; partitioned by tenant |

Yellow labels in the diagram are the matching modules in [`code/garage`](https://github.com/phamtuanchip/agent_book/tree/main/code/garage).
The diagram source is `assets/platform-detail.html` (one file, two languages).

## The contracts that keep you independent

Everything above the runner adapters speaks **your** types. A minimal set, as in
[`code/garage/contracts.py`](../../code/garage/contracts.py):

```python
@dataclass(frozen=True)
class AgentSpec:            # a vehicle in the showroom
    name: str
    description: str
    prompt: str
    tools: tuple[str, ...]  # platform tool names, mapped by each adapter
    model: str
    max_turns: int
    max_budget_usd: float
    effort: str

@dataclass
class Job:                  # a booked trip
    id: str; tenant: str; agent: str; prompt: str; status: str

@dataclass
class RunResult:            # what the bay hands back
    ok: bool; text: str; cost_usd: float; turns: int; session_id: str | None; error: str | None

class Runner(Protocol):     # any workshop bay
    async def run(self, spec: AgentSpec, prompt: str, workdir: str, emit) -> RunResult: ...
```

Rules for these contracts:

- **No vendor imports** in the core. The Claude Agent SDK is imported only inside `ClaudeSDKRunner`.
- **Platform tool names** (`Read`, `Bash`, `orders.lookup`) are mapped to each harness's names by the adapter.
- **Events** use your schema (Chapter 9); adapters translate harness messages and hooks into it.
- **Model names** live in agent specs and are validated against what each adapter supports.

## Portable formats

| Concern | Portable choice | Why |
|---|---|---|
| Tools | **MCP** | Supported by Claude, OpenAI, GitHub Copilot and Google agents (Chapter 17) |
| Project instructions | **AGENTS.md** plus a thin vendor file (CLAUDE.md can point to it) | Converging standard across vendors (Chapter 17) |
| Telemetry | **OpenTelemetry** | Every major agent stack exports it or can |
| Events and audit | Your JSON schema, append-only | You own the history |
| Agent specs | Your JSON/YAML, rendered per adapter | One catalogue, many engines |
| Outputs | Git branches, files, plain reports | Useful whatever produced them |
| Agent-to-agent across organisations | Watch **A2A** (Chapter 17) | Not yet supported by Claude's tools |

## Choosing the bays (runners)

| Runner | Pros | Cons | Use for |
|---|---|---|---|
| **Claude Agent SDK** in your containers | Full Claude Code harness; your network, your data; hooks in your process | You host sandboxes, scale, patch | The default bay for coding, files and shell work |
| **Managed Agents** (beta) | No sandbox to run; stored versioned agents; schedules; multi-agent | Beta; stateful on the vendor side (retention); fewer knobs | Teams that do not want to host sandboxes; long async jobs |
| **Messages API** loop | Smallest dependency; every turn visible | You write tools and context management | Narrow assistants with your own tools only |
| **Another vendor's SDK** | Second source; specific strengths | Different semantics for permissions, hooks, costs | Independence, specific tasks (Chapter 17) |

The dispatcher picks a runner per agent spec (a `runner` field) or per tenant (data-residency rules).

## Session patterns (from the SDK hosting guide)

The Agent SDK runs one `claude` subprocess per session, which owns a shell, a working directory and transcript files.
The [hosting guide](https://code.claude.com/docs/en/agent-sdk/hosting) names four patterns:

| Pattern | Container lifetime | Use for | In the car |
|---|---|---|---|
| **Ephemeral** | One container per job, destroyed after | One-off tasks: fix a bug, extract data | A rental returned after one trip |
| **Long-running** | Persistent containers holding many sessions | Chat bots, inbox agents, high-volume streams | A taxi rank with drivers waiting |
| **Hybrid** | Ephemeral containers that resume from a `SessionStore` | Work that pauses for hours or days | A car returned between trips, with the logbook kept at the office |
| **Multi-agent container** | Several SDK processes in one container | Closely collaborating agents | A convoy sharing one depot |

Starting resources from the guide: about **1 GiB RAM, 5 GiB disk and 1 CPU per agent**, then measure peak memory for
your session lengths: `agents per host = (host RAM − overhead) / per-session RAM ceiling`. For long-running sessions,
pin each session to one container with consistent hashing on the session ID.

## Multi-tenancy: separate customers, separate keys

Every tenant must be isolated from every other on each layer:

| Layer | Isolation |
|---|---|
| Identity | Tenant from the authenticated user, never from the prompt or the model's output |
| Files | A working directory per job; a container per job or per tenant |
| Harness settings | `setting_sources=[]`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, a per-tenant `CLAUDE_CONFIG_DIR` ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)) |
| Sessions | Per-tenant `SessionStore` prefix |
| Network | Per-tenant egress rules at the proxy |
| Tools | MCP servers check the tenant on every call |
| Secrets | Per-tenant credentials injected by the proxy |
| Budgets and quotas | Per tenant in the ledger |
| Data | Retention and region per tenant; what each runner keeps where |

## Request flow: one job end to end

This section describes behaviour over time; the two diagrams above describe structure.

1. A user calls `POST /jobs {agent: "fixer", input: …}`; the gateway authenticates and attaches the tenant.
2. The dispatcher loads the `fixer` spec (version recorded), checks that the tenant may use it, checks quota and
   budget (worst case = the spec's `max_budget_usd`), writes `job.queued`.
3. A worker takes the job when a slot is free, prepares a working directory (a git checkout of the tenant's repo, on a
   new branch), and calls the runner.
4. The runner starts the harness in a sandbox with the spec's tools, limits and the policy hook. Every tool call
   becomes an event; blocked calls become `tool.blocked`.
5. The agent finishes (or hits a limit). The runner returns a `RunResult`; the dispatcher records cost and status and
   stores artifacts (the branch, a report).
6. The gateway notifies the user; anything irreversible (merge) waits for the user's approval (Chapter 14).

## Build or buy, per component

| Component | Usually buy/use | Usually build |
|---|---|---|
| Model | Provider API | — |
| Harness | Agent SDK / Managed Agents | Only a thin adapter |
| Sandbox | Containers, a sandbox provider | Configuration |
| Identity | Your existing identity provider / proxy | Tenant mapping |
| Dispatcher, ledger, catalogue, policy | — | **Yes**: this is your product |
| Observability backend | An OpenTelemetry stack | Your dashboards and alerts |
| Tool gateway | MCP SDKs | The MCP servers for your systems |

The things you build are exactly the things that make you independent: contracts, records, policy and the customer
relationship.

## An exit plan

Write it while things are good:

- Which runner adapters exist, and which agents run on each?
- Can every agent spec be rendered for a second runner? Which features (hooks, subagents) have no equivalent there?
- Are transcripts and artifacts readable without the vendor?
- What does a model retirement or a price change cost you, and how long does the switch take (re-run the evals,
  Chapter 12)?

## Pitfalls

- **Leaking vendor types into your API**: every client then depends on the vendor.
- **The model chooses the tenant, repository or account** from text. Bind them from the authenticated request.
- **One giant shared container** with shared settings and memory.
- **Building your own harness** instead of a dispatcher: you then maintain the manufacturer's work too.
- **No cost ledger**: the first invoice is the first time anyone sees the spend.
- **Pretending to be the manufacturer**: branding and login rules apply (Chapter 2).

## To write
- A sequence diagram for the request flow.
- A `ManagedAgentsRunner` adapter, from the official quickstart, implementing the same `Runner` contract.
- A second-vendor adapter sketch, mapping tools, permissions and hooks.
