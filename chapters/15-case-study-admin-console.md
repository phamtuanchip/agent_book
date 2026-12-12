# 15. Case study: a web admin console built by agents

**Status:** Outline · **Goal:** an end-to-end example that uses every chapter.

> **In the car.** The owner's instrument panel showed warning lights but no way to open the bonnet. This chapter adds
> a locked service hatch: full access to the engine bay, but only for the owner, with an alarm, a logbook and a kill
> switch. It also shows a breakdown in practice: a delegated car that never handed over its deliveries.

## The story
A personal monitoring dashboard (live agent tree, history, host health) only showed warnings; reading the logs still
needed SSH. The goal: an **Admin** tab with a full-privilege web terminal on the host, usable from desktop and mobile.

## Design decisions (and the chapter each illustrates)
- Local PTY, no SSH; tmux-backed tabs that survive a disconnect (Ch. 13).
- Same origin as the dashboard; the terminal runs as a separate process; the dashboard never executes commands (Ch. 7).
- Guardrails even at full privilege: an identity proxy JWT on HTTP + WebSocket, an e-mail allowlist, Origin + CSRF
  checks, a kill switch that stops the backend, session audit without keystrokes (Ch. 7, 9).
- "Warning → log shortcut → fix": the URL carries an alert id, never a command (Ch. 7).
- Admin as the first front-end plugin; a plugin store later, with plugins sandboxed in iframes (Ch. 6).
- Delegation: the first remote agent stalled without pushing and lost its work; the restart ran locally with mandatory
  small pushes (Ch. 4, 11).

## To write
- Screenshots, the final architecture diagram, and the test list.
