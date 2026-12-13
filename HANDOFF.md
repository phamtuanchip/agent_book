# Handoff: Claude Agent Development book

Snapshot of 2026-12-13 (third session), for whoever continues writing.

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
| Draft (full text, examples, pitfalls; each keeps a short "To write" list) | 0 car map, 1-14, 17, 18 platform architecture, 19 build a platform, 16 practice project (labs 1-4 with code; Vietnamese only so far), 20 Claude ecosystem map (Vietnamese only so far), A glossary, B sources |
| Outline | 15 case study (admin console) |

## The backbone: the car map (Chapter 0)
Every chapter opens with an "In the car" box. Keep the mapping consistent:
model = driver · harness = engine and drivetrain · tools = controls · tokens = fuel · context window = field of view ·
guardrails = brakes and barriers · hooks = sensors and interlocks · dashboard = instrument panel · orchestrator =
fleet dispatcher · Anthropic = manufacturer (Messages API = engine only, Tool Runner = engine + gearbox, Agent SDK =
rolling chassis, Managed Agents = leasing with chauffeur, Claude Code = finished car) · agent platform = dealership ·
independent platform = multi-brand dealer. The book's goal: the reader can design and build an independent agent
platform (Chapters 18-19).

## Code
- `code/examples`: manual loop (ch 1), first SDK agent (ch 2), mini eval harness (ch 12).
- `code/hooks`: observer and PreToolUse guard for Claude Code, with `settings.example.json` (ch 7-8).
- `code/garage`: minimal vendor-independent platform: contracts, catalogue, policy, ledger, dispatcher, runners (ch 19).
- `code/watchtower`: read-only dashboard for Chapter 16: token usage from transcripts, Live Map from hook events,
  local web page, SQLite history (`python -m watchtower usage|map|serve|history`).
- `assets/reference/`: a third-party infographic used only as a checklist in Chapter 20, credited to its author;
  never cite it as a source.
- Tests: `python -m unittest discover -s code/tests` (offline; SDK-dependent tests skip without the SDKs). Checked with
  `anthropic` 2.20.0 and `claude-agent-sdk` 0.2.193. No live API run was made in this session (no key): run
  `python code/examples/sdk_first_agent.py` and `python -m garage run` once with a key before publishing widely.

## Suggested next steps (in order)
1. Run the live examples once with an API key and paste real outputs and costs into chapters 1, 2 and 10.
2. Diagrams are architecture views, not flows: `assets/diagram.html` (layered view: channels, platform, agent runtime,
   providers, with interfaces and cross-cutting concerns) and `assets/platform-detail.html` (component and deployment
   view by trust zone, plus data contracts, interfaces, quality attributes, deployment options). One HTML file per
   diagram, two languages: render full page with Playwright, `?lang=vi` → `*.png`, `?lang=en` → `*-en.png` (widths
   2000 / 2500, generous spacing; readers zoom). Keep them in step with chapters 0 and 18 (both editions).
3. Chapter 19 exercises 1-3 (workdir preparation, timeout, HTTP gateway) with tests; then a `ManagedAgentsRunner`
   copied from the official Managed Agents quickstart (never guess the API names).
4. Chapter 16 labs 5 (alerts) and 8 (agent tree from OpenTelemetry) with tests; translate Chapters 16 and 20 into `en/`.
5. Re-check chapter 17 (items listed below) and the beta features named in chapters 2, 9, 13, 18.
6. Chapter 15 after the admin console ships, kept generic.
7. Keep `en/` in step with `chapters/` (Vietnamese is written first). Optional: a sidebar navigation theme.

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
