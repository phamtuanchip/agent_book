# 20. The Claude ecosystem map: from the engine to the car in the showroom

**Status:** Draft · **Goal:** the reader can place every product named Claude in exactly one layer (engine, chassis,
finished car, sales channel), knows which layers they can call from code, and reads an "AI ecosystem" diagram found
online with a critical eye.

> **In the car.** A car maker does not only sell cars. It builds **engines** (models), sells **bare engines** to people
> who build their own (the Messages API), sells **a rolling chassis with engine and gearbox** (the Agent SDK), **leases
> cars with a chauffeur and a car park** (Managed Agents), shows **finished cars** in the showroom (Claude Code, Cowork,
> Claude in Chrome…), and distributes through **other makers' dealers** (Amazon Bedrock, Google Cloud, Microsoft
> Foundry). Behind all that is the **factory and the lab** (training, safety evaluation), where customers never go. This
> chapter maps the whole maker.

> A snapshot taken on 2026-12-13. Every line has a source in [Sources](#sources) and in
> [Appendix B](appendix-b-sources.md). Product names change fast: always check again before you rely on one.

## Why a verified map

There are many "Anthropic Claude Agentic AI Ecosystem" infographics online: dozens of coloured boxes, arrows connecting
everything. They are useful as a checklist, but they usually mix three kinds of box:

1. **Real products with correct names**, for example the Agent SDK, Managed Agents, MCP, Claude Code.
2. **Real products with an old name or version**, for example "Opus 4.8, Sonnet 4.6, Haiku 4.5" while the current
   line is generation 5.x; or "Context Window Cache" whose official name is *prompt caching*.
3. **Internal concepts or guesses drawn as a block you can call**, for example "RLHF Compliance Engine", "Model Weights
   Archive", "Constitutional AI Checker". Those are factory work (training and evaluating models). No API has those
   names, and people building agents do not need them.

The book's rule (see [CLAUDE.md](../../CLAUDE.md)) is that every product fact has an official source. The sections below
apply that rule to such an infographic.

## The maker's six layers

![The Claude ecosystem: the maker's six layers, and how your platform uses each one](../../assets/ecosystem-layers-en.png)

### Layer 1. Engines: the models

| Model | Use for | Standard price (input / output, per million tokens) | Model ID |
|---|---|---|---|
| Claude Fable 5.2 | Hard reasoning, long agent work | $8 / $40 | `claude-fable-5-2` |
| Claude Opus 5.5 | The default for most work: long coding agents, knowledge work | $4 / $20 | `claude-opus-5-5` |
| Claude Sonnet 5.5 | A balance of speed and intelligence | $2 / $10 | `claude-sonnet-5-5` |
| Claude Haiku 5.5 | High volume, low latency: classification, extraction, routing | from $0.10 / from $0.50 | `claude-haiku-5-5` |
| Claude Mythos 5.2 | Selected customers only (*limited availability*) | $8 / $40 | `claude-mythos-5-2` |

All four main models have a 1-million-token context window, up to 128 thousand output tokens and *adaptive thinking*
(the model decides how much to think, tuned with the `effort` parameter) [M1]. The full price list, including Batch API
discounts and cache-read prices, is on the Pricing page [M2].

> **In the car.** These are the maker's engine lines: a big engine for long-haul trucks (Fable), a general-purpose one
> (Opus), an economical one (Sonnet), a small one for delivery vans that run all day (Haiku). A good multi-agent system
> usually fits **several kinds of engine**: a big one to plan, small ones for repetitive work
> ([Chapter 4](04-multi-agent.md), [Chapter 10](10-cost-control.md)).

Older models (Opus 4.x, Sonnet 4.x, Haiku 4.5…) may still be callable, but the docs recommend the newest line and publish
a retirement schedule for each model [M1]. When an infographic says "Opus 4.8, Sonnet 4.6, Haiku 4.5", read it as drawn
at an earlier date.

### Layer 2. Bare engines and parts: the Claude Developer Platform (API)

What you call directly over HTTP or with the `anthropic` SDK:

| Block | What it does | In the car | Chapter |
|---|---|---|---|
| Messages API | Send a conversation, get an answer or a tool request | A bare engine on the test bench | [1](01-the-agent-loop.md) |
| Tool use, Tool Runner | Declare tools; the Tool Runner runs the tool loop for you | A gearbox fitted to the engine | [2](02-harnesses.md) |
| Prompt caching | Stores the repeated start of a prompt; re-reading it is much cheaper [C1] | A pre-filled spare tank | [10](10-cost-control.md) |
| Compaction | Summarises older conversation when the limit is near [C2] | Clearing the cabin to see the road | [5](05-context-engineering.md) |
| Memory tool | Lets Claude read and write a "memory" folder stored by *your application* [C3] | A notebook in the glovebox, kept by the owner | [5](05-context-engineering.md) |
| Files API | Upload a file once, use it many times [C4] | Cargo left at the depot | [6](06-tools-and-integrations.md) |
| Agent Skills | Packs of instructions and scripts Claude loads when needed [C5] | Topic manuals in the glovebox | [6](06-tools-and-integrations.md) |
| MCP | An open protocol connecting Claude to outside tools and data [C6] | The standard accessory socket | [6](06-tools-and-integrations.md) |

The "Context Window Cache" box in the infographics is **prompt caching**. The "Context Store" and "Memory Store" boxes
are closest to the **memory tool** (this layer: you store it) and Managed Agents **memory stores** (layer 3: Anthropic
stores it).

### Layer 3. Chassis and leased cars: ready-made harnesses

| Block | What it is | In the car |
|---|---|---|
| Claude Agent SDK | A Python/TypeScript library holding Claude Code's own harness: the loop, built-in tools, hooks, subagents, MCP [H1] | A chassis with engine, gearbox and brakes; you build the body |
| Claude Managed Agents (**beta**) | Harness and infrastructure run by Anthropic: sandbox, stateful sessions, files, vaults for secrets, memory stores, multi-agent orchestration, with a self-hosted option [H2] | A leased car with chauffeur, parking and servicing |

Managed Agents is in beta (header `managed-agents-2026-04-01`) and is not eligible for Zero Data Retention, because
sessions are stateful resources whose transcripts persist until you delete them [H2]. Weigh that when choosing between
"build the body yourself" (the SDK, [Chapter 19](19-build-a-minimal-platform.md)) and "lease the whole thing".

### Layer 4. Finished cars in the showroom: products for users

| Product | What it is | Notes |
|---|---|---|
| Claude Code | A coding agent in the terminal, IDEs, the desktop app and the browser [P1] | Has plugins and marketplaces [P2], scheduled tasks [P3], GitHub Actions [P4] |
| Claude Cowork | Delegate work from your computer, follow it from your phone, get documents, spreadsheets and slides back; schedule recurring work [P5] | Enterprise plans add administration and OpenTelemetry [P5] |
| Claude in Chrome | Claude reads the page you are signed in to, then clicks, types and fills forms; you decide the next step [P6] | On every paid plan according to the product page [P6] |
| Claude for Microsoft 365 | Claude works in Excel, PowerPoint, Word and Outlook [P7] | Infographics often split it into "Excel" and "PowerPoint" |
| Claude Design | Make designs, prototypes, slides and one-pagers with Claude [P8] | Launched as an Anthropic Labs *research preview* [P9] |
| Claude Tag | Brings Claude into a team's Slack channels [P10] | Infographics often call it "Slack integration" |
| Claude Security | Finds vulnerabilities, verifies findings, proposes patches for you to review [P11] | **Public beta** for Claude Enterprise; a plugin in Claude Code [P12] |

> **In the car.** These are the cars the maker assembles from its own engines and chassis and shows in the showroom. You
> can drive them at once, but you cannot open the gearbox. When you build a platform, these products are **competitors,
> partners or inspiration**, not blocks to build on; the building blocks are in layers 2 and 3.

### Layer 5. Sales channels: where the models can be called

The same model can be called through the Claude API, Amazon Bedrock, Claude Models on Google Cloud, Microsoft Foundry and
Claude Platform on AWS; each channel has its own model IDs and lifecycle dates [M1]. Managed Agents is also available on
Bedrock, Claude Platform on AWS and Google Cloud (managed by Anthropic), all in beta [H2].

> **In the car.** Other makers' dealers selling this maker's cars. The cars are the same; the contract, warranty and
> paperwork follow the dealer. For your platform, this is where data and contracts live: choose the channel by where
> your customers' data must stay ([Chapter 18](18-agent-platform-architecture.md)).

### Layer 6. The factory and the lab: what you cannot call

Training, RLHF, safety evaluation and the principles that shape behaviour are the maker's work. Anthropic publishes
**Claude's constitution**: the principles used in training to shape how Claude behaves [S1]. It explains *why* Claude
declines or agrees, but it is not a checking service you can call. On the customer side, what is public is data policy
(such as Zero Data Retention per feature) and **Access Transparency**, which tells you when Anthropic staff access data
[S2].

> **In the car.** You cannot walk onto the assembly line or into the crash-test hall. You get to see **test results** and
> **the warranty booklet**. The brakes and seatbelts for *your* car you fit yourself: guardrails, hooks, sandboxes, tool
> permissions ([Chapter 7](07-guardrails-and-security.md), [Chapter 8](08-hooks.md)).

## Checking a typical infographic

The table checks each box of the "Anthropic Claude Agentic AI Ecosystem" infographic (by Rakesh Gohel, @rakeshgohel01,
as credited on the image) against the official documentation.

![The third-party "Anthropic Claude Agentic AI Ecosystem" infographic, used as a checklist](../../assets/reference/claude-ecosystem-infographic.gif)

*A third-party reference image, not Anthropic documentation; copyright belongs to its author. Included here to be
checked, not to serve as a source.*

"Not a public product" means no documentation page was found for a block of that name; it does not mean the maker does
not do that work internally.

| Box on the infographic | What the official docs say | Status |
|---|---|---|
| Opus 4.8, Sonnet 4.6, Haiku 4.5 | Still on the list of older models; the current line is Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 [M1] | Outdated |
| Mythos preview | `claude-mythos-preview` is still listed; the newer one is Mythos 5.2, *limited availability* [M1][H2] | Confirmed, superseded |
| Managed Agents | Claude Managed Agents, beta [H2] | Confirmed |
| Agent SDK | Claude Agent SDK [H1] | Confirmed |
| API Core | The Messages API on the Claude Developer Platform [M1] | Confirmed, different name |
| Marketplace | Claude Code's plugin marketplaces: `claude-plugins-official` and `claude-plugins-community` [P2] | Confirmed |
| MCP | Model Context Protocol [C6] | Confirmed |
| Claude Code (dynamic workflows) | Claude Code [P1]; "dynamic workflows" is not a feature name; the closest are subagents, agent teams, scheduled tasks [P3] | Confirmed, described inaccurately |
| Cowork | Claude Cowork [P5] | Confirmed |
| Claude Design | Claude Design, Anthropic Labs [P8][P9] | Confirmed |
| Claude Security | Claude Security, public beta [P11][P12] | Confirmed |
| Chrome / Excel / PowerPoint / Slack | Claude in Chrome [P6]; Claude for Microsoft 365 [P7]; Claude Tag [P10] | Confirmed, different names |
| Context Window Cache | Prompt caching [C1] | Confirmed, different name |
| Memory Store | Managed Agents memory stores [H3]; the API's memory tool [C3] | Confirmed |
| Context Store | No block of this name; the closest are the Files API [C4] and the memory tool [C3] | Not a public product |
| Safe Artifact Repo | Not found | Not a public product |
| Model Weights Archive | Not found; model weights are not released | Not a public product |
| Zero Trust framework | Not found under this name; the closest parts are Managed Agents vaults, permission policies and network-limited sandboxes [H2] | Not a public product |
| Constitutional AI checker | Claude's constitution is a training principle, not a service [S1] | Not a public product |
| RLHF compliance engine, RLHF data preparer, Instruction tuning pipeline, Model safety evaluator | Internal training and evaluation steps | Not a public product |
| Adversarial defense layer | Not found under this name | Not a public product |
| Inference cluster, CI/CD pipeline, Research workflow pipeline | Internal infrastructure, not an API | Not a public product |

**A lesson for beginners.** For any diagram, ask three questions: *Does this box have a documentation page? What do I
call it with (model ID, endpoint, command)? Is it beta or generally available?* A box that cannot answer all three does
not belong in your architecture.

## The full car map

| Part of the maker | In the car | How you use it | Lock-in |
|---|---|---|---|
| Models | Engines | Choose per task, switch with one model ID string | Low behind an adapter |
| Messages API, tool use | Bare engine, gearbox | Write your own loop ([Chapter 1](01-the-agent-loop.md)) | Low |
| Prompt caching, compaction, memory tool | Fuel-saving parts, cabin tidying | Switch on in the request | Medium: names and switches differ between makers |
| Agent SDK | Chassis | Build your platform's runner ([Chapter 19](19-build-a-minimal-platform.md)) | Medium: wrapped in one runner |
| Managed Agents | Leased car with chauffeur | Long jobs, when you do not want to run infrastructure | High: sessions, vaults, memory live with the maker |
| Claude Code, Cowork, Chrome, M365, Design, Tag, Security | Finished cars | Use directly, observe through hooks/OTel | High, but you do not build on them |
| Bedrock, Google Cloud, Foundry | Other makers' dealers | Choose by data location and contract | Low for models, high for the channel's own services |
| MCP, AGENTS.md, OpenTelemetry | Standard socket, manual, diagnostic port | Use wherever you can | Low: open standards |
| Constitution, safety evaluation | Factory, crash-test hall | Read to understand behaviour | Not applicable |

## Memory tool or memory stores: where memory lives

In the car: the **memory tool** is a notebook you keep in the dealership's own drawer; Claude only says "write this line
on that page", and your people hold the pen. **Memory stores** are a filing cabinet in the maker's warehouse, brought out
and put in the car for each trip.

| | Memory tool [C3] | Managed Agents memory stores (**beta**) [H3] |
|---|---|---|
| Who stores the data | **Your application**: Claude sends `view`, `create`, `str_replace`, `insert`, `delete`, `rename` on `/memories/...` paths and your code carries them out | **Anthropic**: a workspace-scoped store, attached to a session and mounted as a folder under `/mnt/memory/` in the sandbox |
| How to enable | Add `{"type": "memory_20250818", "name": "memory"}` to `tools` and write the handler; the Python SDK has `BetaAbstractMemoryTool` and `BetaLocalFilesystemMemoryTool` | Create a store (`client.beta.memory_stores.create`) and attach it in `resources` when **creating** the session; it cannot be added to a running session |
| Lifetime | As long as you like | Until you delete it; every change creates an immutable **version** (audit trail, point-in-time recovery) |
| Limits | Your own | 100 kB per memory, 10,000 memories per store, at most 8 stores per session |
| Access | Decided by your handler (per user, per tenant) | `read_write` (default) or `read_only` per attached store |
| ZDR (zero data retention) | **Eligible** (except some models with their own retention requirements): the data stays with you | **Not eligible** (except self-hosted Managed Agents under Legacy ZDR) |
| Status | Stable | Beta, header `agent-memory-2026-07-22` |
| Fits | Your platform on the Messages API or the Agent SDK, when data must stay in your systems | When you already use Managed Agents and accept that the data lives at Anthropic |

Two shared warnings, both in the official docs:

- **Paths outside `/memories`** must be refused by the memory tool handler (path traversal); that is your job, not the
  model's.
- **Prompt injection can write into memory.** An agent that reads untrusted content (web pages, user input) and may write
  to a store can be tricked into writing malicious instructions, which later sessions then read as trusted memory. Use
  `read_only` for reference stores; with the memory tool, separate memory per user so one user cannot poison another's.

**A runnable example:** [`code/examples/sqlite_memory.py`](../../code/examples/sqlite_memory.py) implements the memory
tool on SQLite, one space per user, with path-traversal checks and a size cap per file. It subclasses
`BetaAbstractMemoryTool`, so it plugs straight into the `anthropic` SDK's Tool Runner. The offline tests
([`code/tests/test_sqlite_memory.py`](../../code/tests/test_sqlite_memory.py)) call it exactly as the Tool Runner does
(`tool.call({...})`): all six commands, `../` paths refused, and user `bob` cannot see `alice`'s files. A real model call
needs an API key and was not run while writing the book.

## What this means for someone building an independent platform

- **Build on layers 2 and 3, observe layer 4.** Your platform calls the API or the SDK through an adapter; the showroom
  products are things your users may use alongside, and you observe them through hooks and OpenTelemetry
  ([Chapter 9](09-observability.md), [Chapter 16](16-practice-project-ai-orchestration.md)).
- **Mark beta in the code.** Managed Agents, Claude Security and many `betas` headers can change. Wrap them behind a
  configuration flag and a test, the way [`code/examples/manual_loop.py`](../../code/examples/manual_loop.py) wraps the
  fallback feature.
- **Keep data on your side when needed.** The memory tool stores in your application; memory stores store at Anthropic.
  Choose by your customers' data requirements, not by convenience.
- **Update the map on a schedule.** Set a quarterly reminder to reopen the Models overview and the product list; an
  independent platform outlives the name of any product.

## Sources

All opened on 2026-12-13.

- [M1] Models overview: https://platform.claude.com/docs/en/about-claude/models/overview
- [M2] Pricing: https://platform.claude.com/docs/en/about-claude/pricing
- [C1] Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- [C2] Compaction: https://platform.claude.com/docs/en/build-with-claude/compaction-threshold
- [C3] Memory tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool
- [C4] Files API: https://platform.claude.com/docs/en/build-with-claude/files
- [C5] Agent Skills: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- [C6] MCP: https://modelcontextprotocol.io
- [H1] Agent SDK overview: https://code.claude.com/docs/en/agent-sdk/overview
- [H2] Claude Managed Agents overview (beta): https://platform.claude.com/docs/en/managed-agents/overview
- [H3] Managed Agents memory stores: https://platform.claude.com/docs/en/managed-agents/memory
- [P1] Claude Code overview: https://code.claude.com/docs/en/overview
- [P2] Anthropic's plugin marketplaces: https://code.claude.com/docs/en/plugins/anthropic-marketplaces
- [P3] Scheduled tasks: https://code.claude.com/docs/en/routines
- [P4] Claude Code GitHub Actions: https://code.claude.com/docs/en/github-actions
- [P5] Claude Cowork: https://claude.com/product/cowork
- [P6] Claude in Chrome: https://claude.com/claude-for-chrome
- [P7] Claude for Microsoft 365: https://claude.com/claude-for-excel
- [P8] Claude Design: https://claude.com/product/claude-design
- [P9] Introducing Claude Design by Anthropic Labs: https://www.anthropic.com/news/claude-design-anthropic-labs
- [P10] Claude Tag: https://code.claude.com/docs/en/claude-tag
- [P11] Claude Security: https://claude.com/product/claude-security
- [P12] The Claude Security plugin for Claude Code: https://code.claude.com/docs/en/claude-security
- [S1] Claude's constitution: https://www.anthropic.com/constitution
- [S2] Access Transparency: https://platform.claude.com/docs/en/manage-claude/access-transparency

## To write
- Run the SQLite memory tool for real with an API key: two sessions, the second remembers what the first wrote.
- A quarterly update: new models, new products, beta status.
