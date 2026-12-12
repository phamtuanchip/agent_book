# Handoff: Claude Agent Development book

Snapshot of 2026-12-12, for whoever continues writing.

## Where things are
- Repo: https://github.com/phamtuanchip/agent_book (public, branch `main`).
- Site: https://phamtuanchip.github.io/agent_book/ (GitHub Pages from `main` /, Jekyll theme Cayman, `jekyll-relative-links`
  turns `.md` links into `.html`). A push to `main` rebuilds it in about a minute.
- Layout: `README.md` (home, table of contents, guide for writers) · `chapters/NN-*.md` · `assets/` (`diagram.html` is
  the source of `agent-architecture.png`) · `_config.yml` · `CLAUDE.md` (standing rules for agents working here).

## Chapter status
| Status | Chapters |
|---|---|
| Draft (content in place; expand + add examples) | 1 loop, 2 harnesses, 3 defining agents, 4 multi-agent, 7 guardrails, 8 hooks, 9 observability, 17 ecosystem comparison, A glossary, B sources |
| Outline (header + bullets + "To write") | 5 context engineering, 6 tools & integrations, 10 cost, 11 reliability, 12 evals, 13 unattended agents, 14 human in the loop & governance, 15 case study (admin console), 16 practice project (ai-orchestration labs) |

## Suggested next steps (in order)
1. Verify every "What Claude already offers (verify in the docs)" list in chapters 5, 6, 13 against the official docs and
   link each item in Appendix B.
2. Write chapters 1-4 fully, each with one runnable example (the Agent SDK `query()` sample in chapter 2: copy the API
   names from the official docs, never guess).
3. Chapter 16 labs 1-3 with starter code and tests (observer hook → transcript tokens → live tree).
4. Re-check chapter 17 before publishing it widely. Items confirmed only from search snippets: the Codex subagent file
   format, the Codex OpenTelemetry config, the Copilot IDE list, `claude mcp serve`; the Jules shutdown dates come from a
   secondary source; the Antigravity CLI licence was not found.
5. Chapter 15 after the admin console ships: architecture diagram, screenshots (desktop + 390 px), test list. Keep it
   generic (see the publishing rules below).
6. Optional: a better book theme (e.g. a sidebar navigation theme) once the chapters stabilise.

## Publishing rules (the repo is public)
- No company or client information: no company/product names from work, ticket keys, internal service or repo names,
  people's names, hostnames, domains of private systems, admin URLs, IDs, e-mails or secrets. Use neutral examples
  (`my-dashboard`, `example.com`, agent names like `coder`, `reviewer`).
- Before every push, grep the tree for anything private and look at any new image.
- Commit as the personal identity (`Pham Tuan <phamtuanchip@gmail.com>`), already set in this clone's git config.
- English text; the glossary keeps the Vietnamese terms.

## Origin of the material
The first drafts come from a working session on 2026-12-12: an explainer of the agent loop, harnesses, the Agent SDK,
fork vs fresh agents, hooks and their token cost, guardrail layers, the "instrument panel" analogy for an agent
dashboard, a check of the official Anthropic observability options, and a researched comparison of the four ecosystems.
