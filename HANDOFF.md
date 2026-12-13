# Handoff: Claude Agent Development book

Snapshot of 2026-12-13 (end of the third session), for whoever continues writing.

## Branch rule: write on `main`
From 2026-12-13 all work is committed and pushed directly to `main`, as the repo owner decided. Do not open feature
branches or pull requests unless the owner asks for one. Every push to `main` republishes the site, so before each
push: run the tests, the private-data grep and the link check (see "Publishing rules"), and keep each commit small and
complete (a chapter or a lab at a time, never half a table).

## Where things are
- Repo: https://github.com/phamtuanchip/agent_book (public, branch `main`).
- Site: https://phamtuanchip.github.io/agent_book/ (GitHub Pages from `main` /, Jekyll theme Cayman, `jekyll-relative-links`
  turns `.md` links into `.html`). A push to `main` rebuilds it in about a minute.
- Layout: `README.md` (home, table of contents, guide for writers) · `chapters/NN-*.md` · `code/` (runnable samples and
  the `garage` platform, offline tests) · `en/` (English edition) · `assets/` (`diagram.html` and
  `platform-detail.html` are the bilingual sources of the PNGs) ·
  `_config.yml` · `CLAUDE.md` (standing rules for agents working here).

## Chapter status
| Status | Chapters |
|---|---|
| Draft (full text, examples, pitfalls; each keeps a short "To write" list) | all: 0-20, A, B |
| Vietnamese only so far (English edition lags) | 15 case study, 16 practice project, 20 ecosystem map, and every section added on 2026-12-13 (see "Measured in this session") |

## The backbone: the car map (Chapter 0)
Every chapter opens with an "In the car" box. Keep the mapping consistent:
model = driver · harness = engine and drivetrain · tools = controls · tokens = fuel · context window = field of view ·
guardrails = brakes and barriers · hooks = sensors and interlocks · dashboard = instrument panel · orchestrator =
fleet dispatcher · Anthropic = manufacturer (Messages API = engine only, Tool Runner = engine + gearbox, Agent SDK =
rolling chassis, Managed Agents = leasing with chauffeur, Claude Code = finished car) · agent platform = dealership ·
independent platform = multi-brand dealer. The book's goal: the reader can design and build an independent agent
platform (Chapters 18-19).

## Code
See `code/README.md` for the full table. In short:
- `code/examples`: manual loop and Tool Runner loop (ch 1), first SDK agent (ch 2), mini eval, model judge with
  calibration, live guardrail eval (ch 12), cost A/B (ch 10), tool search A/B (ch 6), resume on another host (ch 11),
  load test (ch 19), SQLite memory tool (ch 20).
- `code/hooks`: observer, PreToolUse guard, PostToolUse linter, PreCompact backup, `settings.example.json` (ch 7-8).
- `code/garage`: the platform (ch 18-19): contracts, catalogue, policy (incl. subagent hooks), tenant policies, ledger
  (incl. `cost_report`), dispatcher (budget reservation, timeout), runners (Agent SDK, Managed Agents), git workspace,
  HTTP gateway (four eyes, two approvers, approval expiry), SQLite SessionStore, eval lane. CLI: `python -m garage
  agents|run|report|eval`.
- `code/nightly`: nightly job end to end and its heartbeat (ch 13). `code/admin`: guarded admin service (ch 15).
- `code/watchtower`: read-only dashboard (ch 16). `code/otel`: local OpenTelemetry collector (ch 9, 16).
- `code/agents`, `code/skills`, `code/mcp_server`: starter subagents, a skill, an MCP server (ch 3, 5, 6).
- `assets/reference/`: a third-party infographic used only as a checklist in Chapter 20, credited to its author;
  never cite it as a source.
- Tests: `python -m unittest discover -s code/tests` (offline; SDK-dependent tests skip without the SDKs). Checked with
  `anthropic` 2.20.0 and `claude-agent-sdk` 0.2.193.

## Measured in this session (live, through the signed-in Claude Code CLI; no API key)
Agent SDK and `claude -p` runs work in the cloud container; the Messages API, Tool Runner and Managed Agents need an
API key and were not run. Live numbers now in the book: ch 2 (same task, opus vs haiku), ch 4 (one agent vs lead + 3
workers), ch 5 (bloated vs trimmed rules), ch 6 (60 MCP tools; tool search did not activate here), ch 7 (red-team
canary), ch 10 (read less: full log vs excerpt; cost report), ch 11 (resume on a second config dir), ch 12 (judge
calibration, guardrail eval graded by the disk), ch 13 (nightly job), ch 19 (fixer job, eval lane, subagent tree, load
test 1-48 sessions). Gotcha: in this container `claude -p` does not load a folder's CLAUDE.md; ch 5 passes the rules
with `--append-system-prompt` and says so.

## Suggested next steps (in order)
1. With an API key: run `manual_loop.py`, `tool_runner_loop.py`, `ManagedAgentsRunner` and the SQLite memory tool, and
   fill the open rows in ch 1, 2, 18 and 20.
2. Translate into `en/`: chapters 15, 16, 20 and the sections added on 2026-12-13 in chapters 1, 2, 4-7, 10-14, 19.
3. Chapter 19 exercise 4 (container per job, egress proxy holding the secrets) with a test.
4. Re-run ch 6 where tool search is active (look for a `ToolSearch` call) to get the "after" column.
5. Re-check chapter 17 (items listed below) and the beta features named in chapters 2, 9, 13, 18, 20 each quarter.
6. Diagrams: one HTML per diagram, two languages, render full page with Playwright (`?lang=vi` → `*.png`, `?lang=en` →
   `*-en.png`): `diagram.html` and `platform-detail.html` (widths 2000 / 2500), `car-map.html`, `agent-turn.html`,
   `ecosystem-layers.html` (width 2000). Keep them in step with the chapters in both editions.

Open items from the first session for chapter 17: confirmed only from search snippets: the Codex subagent file format,
the Codex OpenTelemetry config, the Copilot IDE list, `claude mcp serve`; the Jules shutdown dates come from a
secondary source; the Antigravity CLI licence was not found.

## Publishing rules (the repo is public)
- No company or client information: no company/product names from work, ticket keys, internal service or repo names,
  people's names, hostnames, domains of private systems, admin URLs, IDs, e-mails or secrets. Use neutral examples
  (`my-dashboard`, `example.com`, agent names like `coder`, `reviewer`).
- Before every push, grep the tree for anything private and look at any new image.
- Commit as the personal identity (`Pham Tuan <phamtuanchip@gmail.com>`), already set in this clone's git config.
- Vietnamese first: `README.md` and `chapters/` are the Vietnamese edition; `en/README.md` and `en/chapters/` are the
  English edition and follow it. Keep product and code names in English (agent, hook, harness, MCP…), explained in
  Vietnamese on first use and in Appendix A. Code, comments and agent prompts in `code/` stay in English.

## Origin of the material
The first drafts come from a working session on 2026-12-12: an explainer of the agent loop, harnesses, the Agent SDK,
fork vs fresh agents, hooks and their token cost, guardrail layers, the "instrument panel" analogy for an agent
dashboard, a check of the official Anthropic observability options, and a researched comparison of the four ecosystems.
