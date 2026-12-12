# 7. Guardrails and security

**Status:** Draft · **Goal:** the reader can place every safety rule on the layer that actually enforces it.

## Layers

| Layer | Where | Example |
|---|---|---|
| 1. Model | Training + safety classifiers | Refuses dangerous requests |
| 2. Instructions (soft) | System prompt, CLAUDE.md, agent prompts | "Never merge without asking" |
| 3. Harness (hard) | `settings.json` allow/ask/deny rules, per-agent tool lists, permission modes | A reviewer agent with read-only tools |
| 4. OS sandbox | Bash in a sandbox: filesystem write allowlist, network proxy allowlist | Cannot write outside the project |
| 5. Hooks | PreToolUse / PostToolUse scripts | Block `rm -rf`, block pushes to main |
| 6. Environment | Branch protection, CI, review, token scopes, identity-aware proxies | A PR needs green CI + review |
| 7. Human | Approval steps | Ask before merge or deploy |

The soft layer can be ignored by the model; anything dangerous must also be blocked by a hard layer (3-6).

## Threats to cover
- Prompt injection from untrusted content (web pages, tickets, CVs, e-mail): delimit it, and never let model output
  choose tenants, IDs, URLs or queries without validation.
- Secrets: only from a secret store; never in prompts, logs or commits.
- Powerful tools (a root shell, deploys): separate process, authentication on every request, kill switch, audit.

## To write
- Permission modes (ask, accept edits, auto…) and when each is acceptable.
- A worked example: a web terminal protected by an identity proxy + allowlist + CSRF + audit (Chapter 15).
