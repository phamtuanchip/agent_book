# 14. Human in the loop and governance

**Status:** Draft · **Goal:** a team (or a platform's customers) can let agents work without losing control, and can
show who did what.

> **In the car.** Every car is registered, every driver is licensed, the fleet has an insurance policy and a rule book,
> the logbook can be audited, and some things (selling the car, driving abroad) need the owner's signature. A
> dealership adds its own layer: who may test-drive, which cars may leave the lot, who signs the papers.

## Approval points

Put a human approval on actions that are **irreversible**, **outward-facing** or **expensive**:

- merging, deploying, changing infrastructure or permissions;
- messages to other people (e-mail, chat, comments under someone's name);
- spending money, deleting data, exporting data.

Make approvals **enforced**, not polite: the agent should lack the permission (a draft PR it cannot merge, a token
without deploy rights), and the approval UI grants it for one action. Ways to wire it:

| Mechanism | Where |
|---|---|
| `can_use_tool` callback / `permission_mode="default"` | Agent SDK: your UI asks the user ([permissions](https://code.claude.com/docs/en/agent-sdk/permissions)) |
| PreToolUse hook returning `ask` | Claude Code and the SDK |
| Tool confirmation events / permission policies | Managed Agents (`always_ask` on a tool) |
| Branch protection, required reviews, environments with approvers | Git hosting, CI/CD |

Approvals are expensive for humans. If people approve everything without reading, the approval point is too fine:
move it to the branch or the release, not each command.

## Agents as code

Agent definitions, skills, hooks, prompts, MCP configs and policies are code:

- keep them in git, reviewed by pull request;
- version them; a production run records which version of each it used;
- test them (Chapter 12) before they change;
- give them owners.

Managed Agents store agents as versioned objects; sessions pin a version. In your own platform, store the agent spec's
version or commit hash on every job ([`code/garage`](https://github.com/phamtuanchip/agent_book/tree/main/code/garage) keeps specs as files for that reason).

## A one-page team policy (template)

```text
AGENT POLICY: <team>                                       owner: <name>, reviewed: <date>

1. Allowed uses     Coding on branches, reviews, docs, log analysis, test generation.
2. Not allowed      Production credentials in agent environments; customer data in prompts
                    unless the data-handling rules below are met.
3. Approval needed  Merge to main, deploy, infrastructure changes, messages to customers,
                    any spend above $<N> per run.
4. Tools            Agents get the minimum tools for their role (see agents/*.md).
                    bypassPermissions only in disposable CI containers.
5. Data             What may be sent to the model provider: <classes>. Retention settings: <…>.
                    No secrets in prompts, logs, commits.
6. Identity         Agents act under their own service identities, never a person's account.
                    Commits and comments are marked as agent-generated.
7. Audit            Every run records: who started it, agent + version, model, tools used,
                    cost, result, links to transcript and artifacts. Kept <N> days.
8. Budgets          Per run, per user per day, per team per month.
9. Incidents        Kill switch: <how>. Report to: <where>. Post-mortem within <N> days.
10. Review          This policy and the agent catalogue are reviewed every <N> months.
```

## Audit trail

For every run you should be able to answer: who asked for it, which agent (and version), which model, what it could
do, what it did (tools called, files changed, commands run, blocked attempts), what it cost, what it produced, and who
approved what. The events in Chapter 9 plus the transcript cover this; keep both under access control and a retention
period.

## Data and legal

- **What leaves your organisation**: everything in the context is sent to the model provider. Classify data and decide
  what may go. Check the provider's data-retention options; some features are not eligible for zero data retention
  (Managed Agents is stateful and, as of this writing, not ZDR or HIPAA eligible:
  [overview](https://platform.claude.com/docs/en/managed-agents/overview)).
- **Terms**: products built on the Agent SDK fall under Anthropic's Commercial Terms; third parties may not offer
  claude.ai login or rate limits without approval; branding must not imitate Claude Code
  ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)).
- **Disclosure and attribution**: follow your organisation's rules for marking AI-generated commits, comments and
  messages.

## Governance on a platform

When you serve other people (Chapter 18), governance becomes a product feature:

| Customer needs | Platform provides |
|---|---|
| "Who in my team ran what?" | Per-tenant audit log and export |
| "Our agents may never push to main" | Per-tenant policy rules enforced in hooks and tokens |
| "Cap our spend" | Tenant budgets (Chapter 10) |
| "Our data stays in region X / is not retained" | Region and retention options per tenant, honest documentation of what each harness keeps |
| "Approve before sending" | Approval workflow in the UI |

In the car: the dealership does the registration, insurance papers and paperwork for its customers, so they can just
drive.

## Pitfalls

- **Rubber-stamp approvals.**
- **Agents using a person's credentials**, so the audit trail blames a human for an agent's action.
- **Policy without enforcement.**
- **No owner** for the agent catalogue: definitions drift and nobody notices.

## To write
- A worked approval flow in the practice project: draft → review → approve → merge, with the audit records it leaves.
