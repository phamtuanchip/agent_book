# CLAUDE.md

This repo is a public book, "Claude Agent Development", published with GitHub Pages. Read `HANDOFF.md` first, then
the "Guide for writers" in `README.md`.

- One chapter per file in `chapters/`. Keep each chapter's header (Status, Goal) and its "To write" list; update the
  status in the README table when a chapter changes.
- Every product fact links to an official source in `chapters/appendix-b-sources.md`; mark beta/preview features;
  never guess SDK names; code samples must run.
- The repo is public: no company/client data, internal names, hostnames, private URLs, IDs, e-mails or secrets. Grep
  before every push.
- Links between chapters are relative `.md` links (the Pages build converts them).
- To change the diagrams, edit `assets/diagram.html` / `assets/platform-detail.html` (one file, two languages) and
  re-render full-page PNGs with Playwright: `?lang=vi` → `agent-architecture.png` / `platform-detail.png`, `?lang=en` →
  `*-en.png` (widths 2000 / 2500; generous spacing, readers zoom).
- The book is written in Vietnamese first (`README.md`, `chapters/`); the English edition in `en/` follows.
