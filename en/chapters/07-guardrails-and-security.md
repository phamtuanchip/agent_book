# 7. Guardrails and security

**Status:** Draft · **Goal:** the reader can place every safety rule on the layer that actually enforces it, and
design a safe default for agents that run without a human watching.

> **In the car.** Safety is layered: a careful driver, the driving rules in the handbook, a speed limiter and brakes
> that work whatever the driver thinks, a fenced test yard, interlocks that refuse to start without a seat belt, road
> barriers and traffic law, and finally the owner who must sign before the car is sold. A rule written only in the
> handbook is a wish. Anything that must never happen needs a brake or a barrier, not a sentence.

## The layers

| Layer | Where | Example | Hard or soft? |
|---|---|---|---|
| 1. Model | Training and safety classifiers | Declines a harmful request (`stop_reason: "refusal"`) | Soft for your rules |
| 2. Instructions | System prompt, CLAUDE.md, agent prompts | "Never merge without asking" | **Soft**: advice |
| 3. Harness permissions | Tool lists, allow/ask/deny rules, permission modes | A reviewer agent with read-only tools | Hard |
| 4. OS sandbox | Filesystem and network isolation for `Bash` | Cannot write outside the project, cannot reach unknown hosts | Hard |
| 5. Hooks | PreToolUse / PostToolUse code | Block `rm -rf`, block pushes to `main` | Hard (within its patterns) |
| 6. Environment | Containers, egress proxy, branch protection, CI, token scopes, identity proxy | A PR needs green CI and a review; the agent's token cannot delete repos | Hard |
| 7. Human | Approval steps | Ask before merge, deploy, sending e-mail | Hard if the approval is enforced |

The rule of the chapter: **the soft layer can be ignored, so everything dangerous must also be blocked by a hard
layer (3-7)**. Prefer layers further from the model: a token that lacks the permission is stronger than a hook that
pattern-matches a command, which is stronger than a sentence in a prompt.

## Layer 3: permissions in the harness

The Agent SDK and Claude Code evaluate hooks, deny rules, allow rules, the permission mode and your `can_use_tool`
callback in a fixed order ([SDK permissions](https://code.claude.com/docs/en/agent-sdk/permissions)). The modes, from
the [agent loop docs](https://code.claude.com/docs/en/agent-sdk/agent-loop):

| Mode | Behaviour | Acceptable for |
|---|---|---|
| `default` | Calls not covered by allow rules go to your approval callback; no callback means deny | Interactive apps with a UI for approvals |
| `acceptEdits` | Auto-approves file edits and common filesystem commands in the working directories | A developer's own machine, trusted project |
| `plan` | Explores and plans; edits go to the approval callback | Review before a big change |
| `dontAsk` | Never prompts: pre-approved calls run, everything that would prompt is denied | **Headless agents** with nobody to approve |
| `auto` | A model classifier reviews actions and allows or blocks each ([auto mode](https://code.claude.com/docs/en/permission-modes)) | Autonomous agents that still want a check |
| `bypassPermissions` | Runs everything without asking | Only isolated, disposable environments (CI containers) |

Rules can be scoped: `Bash(npm test *)` allows only test runs; `Bash(rm *)` in `disallowed_tools` denies matching
calls. In the car: a valet key opens the door and starts the engine but not the boot.

For a platform the safe default is: **a minimal `tools` list + matching `allowed_tools` + `dontAsk`**, inside a
sandbox. That is what [`code/garage/runners.py`](../../code/garage/runners.py) does.

## Layer 4: the sandbox

Claude Code can run `Bash` inside an OS sandbox (Seatbelt on macOS, bubblewrap on Linux) with a filesystem write
allowlist and a network proxy allowlist ([sandboxing](https://code.claude.com/docs/en/sandboxing),
[engineering post](https://www.anthropic.com/engineering/claude-code-sandboxing)). For services built on the SDK, the
docs recommend running each agent in a sandboxed **container** for process isolation, resource limits, network control
and an ephemeral filesystem, with Docker, gVisor or Firecracker as self-hosted options
([hosting](https://code.claude.com/docs/en/agent-sdk/hosting),
[secure deployment](https://code.claude.com/docs/en/agent-sdk/secure-deployment)).

In the car: the fenced test yard. Inside, the car may do anything; the fence decides what "anything" can damage.

## Layer 5: hooks as brakes

A PreToolUse hook sees every tool call before it runs and can deny it. Two versions are in the code folder:

- [`code/hooks/guard_bash.py`](../../code/hooks/guard_bash.py) for Claude Code (exit code 2 blocks, stderr is the reason);
- [`code/garage/policy.py`](../../code/garage/policy.py) for the Agent SDK (returns `permissionDecision: "deny"`).

```python
async def pre_tool_use(input_data, tool_use_id, context):
    command = input_data.get("tool_input", {}).get("command", "")
    reason = bash_block_reason(command) if input_data.get("tool_name") == "Bash" else None
    if reason:
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"Blocked by platform policy: {reason}",
        }}
    return {}   # no decision: normal permission rules apply
```

A pattern list is a **seat belt, not a cage**: `rm -r -f`, a script file or `python -c` can do the same damage. Use
hooks for clear, common mistakes and for audit; use the sandbox and the environment for real containment.

## Threats to cover

### Prompt injection

Anything the agent reads can contain text that looks like an instruction: a web page, a ticket, a CV, an e-mail, a
code comment, a tool result, even another agent's report. The model may follow it.

Risk is highest when one agent has all three of: **access to private data**, **exposure to untrusted content**, and
**a way to send data out** (web requests, e-mail, pushes). Remove at least one of the three for any agent that reads
untrusted input.

Defences:

- Keep untrusted content clearly delimited and labelled as data.
- Never let model output alone choose tenants, account IDs, URLs, SQL or shell commands that reach production;
  validate them in code.
- Give agents that read untrusted content fewer tools and no outbound network, or an egress allowlist.
- Require human approval for outward or irreversible actions (Chapter 14).

### Secrets

- Secrets come from a secret store, never from prompts, CLAUDE.md, logs or commits.
- Better still, keep them **out of the agent's environment entirely**: route outbound calls through a proxy that adds
  the credential after the request leaves the sandbox (the pattern in
  [hosting](https://code.claude.com/docs/en/agent-sdk/hosting)). The agent can then leak nothing it never had.
- Scan diffs before commit; the agent sees what you see.

### Powerful tools

A root shell, deploy tools, database writes, payment APIs: run them as a separate process with its own
authentication on every request, a kill switch, an audit log, and a human approval step. The web terminal in
Chapter 15 is a worked example.

### Multi-tenant leaks (platforms)

In a shared host, one tenant's settings, memory or files must not reach another's agent. The SDK docs list the
switches: `setting_sources=[]`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, a per-tenant `CLAUDE_CONFIG_DIR`, a per-tenant
working directory, per-tenant session storage and egress rules
([hosting: multi-tenant isolation](https://code.claude.com/docs/en/agent-sdk/hosting)). Chapter 18 builds on this.

## A safe default for an unattended agent

```text
tools            minimal list for the role
permissions      allowed_tools = tools, permission_mode = "dontAsk"
limits           max_turns, max_budget_usd, a wall-clock timeout in your dispatcher
filesystem       a fresh working directory per job, in a container
network          egress proxy with an allowlist; credentials injected by the proxy
hooks            PreToolUse policy + PostToolUse audit
output           a branch or a draft, never a direct change to production
human            approval for merge, deploy, outbound messages
```

## Pitfalls

- **Policy in the prompt only.**
- **`bypassPermissions` on a machine you care about.**
- **One agent with private data, untrusted input and outbound access.**
- **Long-lived, broad tokens** in the agent's environment.
- **Trusting a subagent's report** as if it were your own instruction. Claude Code scans subagent output for
  instruction-shaped patterns, but treat it as data anyway ([SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)).

## To write
- A worked example: a web terminal protected by an identity proxy + allowlist + CSRF + audit (Chapter 15).
- A red-team exercise: an injected instruction in a fetched page, and which layer stops it.
