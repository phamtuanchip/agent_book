# 15. Case study: a web admin console built by agents

**Status:** Draft · **Goal:** one end-to-end example that uses every chapter: from a request that sounds simple ("let
me see the logs on my phone") to a service with locks, a logbook and a kill switch, built by an agent and approved by
a person.

> **In the car.** The owner's dashboard shows warning lights but offers no way to open the bonnet. This chapter adds a
> locked service hatch: you can reach the engine bay, but only the owner, with an alarm, a logbook and an emergency
> cut-off. It also tells a real incident from the build: a car that was sent out and never came back with the goods.

> The case is told in general terms: every host name, domain and e-mail address in this chapter is an example
> (`my-dashboard`, `example.com`). The code is in [`code/admin`](../../code/admin), with tests, and runs without an API
> key.

## The story

The project owner has a personal monitoring dashboard like the one in [Chapter 16](16-practice-project-ai-orchestration.md):
a Live Map of agents, history, server health. The dashboard is **read-only**. When the "disk almost full" light comes on
at midnight, reading a log still means opening a laptop, starting the VPN and SSH-ing into the server. The request to the
coding agent is short:

> Add an **Admin** tab to the dashboard so I can read logs and restart services, from my laptop and from my phone.

It sounds like a UI feature. In fact it turns a read-only screen into **a door into the server**. Every decision below
turns on one question: *if someone else opens this door, what can they do?*

## The final architecture

```text
 Phone / laptop
        │  HTTPS
        ▼
 ┌──────────────────────────┐   edge: single sign-on, signs a JWT
 │ Identity proxy           │   (a cloud authentication service, or a self-hosted proxy)
 └──────────┬───────────────┘
            │  forwards only to 127.0.0.1, with Authorization: Bearer <JWT>
   ┌────────┴───────────────────────────────────────────────┐
   │ Server                                                 │
   │  ┌──────────────────────┐    ┌──────────────────────┐  │
   │  │ watchtower :8765     │    │ admin :8766          │  │
   │  │ READ-ONLY            │    │ separate process     │  │
   │  │ Live Map, history    │    │ guard → action → log │  │
   │  │ alerts with links    │───▶│ /alert/<id>          │  │
   │  └──────────────────────┘    └─────────┬────────────┘  │
   │                                        │ fixed list of actions
   │                       allowed logs ◀───┤──▶ systemctl restart <allowed service>
   │                                        ▼
   │                              ~/.admin-audit.jsonl  ·  ~/.admin-disabled (kill switch)
   └────────────────────────────────────────────────────────┘
```

Compared with the [detailed diagram in Chapter 18](18-agent-platform-architecture.md), this is a very small version of
the same idea: an edge (the identity proxy), a read plane (watchtower), an action plane (admin) in its own process, and
an audit log in the data tier.

![The Admin page opened from a "disk-low" alert: the tail_log action is preselected and its result is shown below](../../assets/admin-console.png)

## Design decisions (and the chapter each one illustrates)

| # | Decision | Why | Chapter | In the code |
|---|---|---|---|---|
| 1 | Admin is a **separate process**; the dashboard stays read-only | A bug in the viewing page never becomes a bug that runs commands; switching admin off does not lose the dashboard | [7](07-guardrails-and-security.md), [18](18-agent-platform-architecture.md) | `admin/server.py` |
| 2 | Listens on `127.0.0.1` only; the identity proxy is the only way in | No port open straight to the Internet | [7](07-guardrails-and-security.md) | `make_server` |
| 3 | **The service checks the JWT itself**; it does not trust the proxy blindly | A request that goes around the proxy (a misconfiguration, another process on the machine) is still refused | [7](07-guardrails-and-security.md) | `Guard.identity`, `verify_hs256` |
| 4 | An e-mail allowlist after authentication | Signed in does not mean allowed | [7](07-guardrails-and-security.md), [14](14-human-in-the-loop-and-governance.md) | `allowed_emails` |
| 5 | **Origin + CSRF** checks on every state-changing request | Another page cannot make the owner's browser click for them | [7](07-guardrails-and-security.md) | `Guard.check_write` |
| 6 | The **kill switch** is a file: if it exists, every request gets 503 | Can be thrown from SSH, from an agent, from an alert script; switching back on takes a person | [11](11-reliability.md), [14](14-human-in-the-loop-and-governance.md) | `kill_file` |
| 7 | A **fixed list of actions**, arguments checked, no command string from the request | Nothing to inject (*command injection*); `systemctl` gets an argument list, no shell | [7](07-guardrails-and-security.md) | `admin/actions.py` |
| 8 | "Alert → shortcut → fix": the URL carries an **alert id**, not a command | A link in a chat or an e-mail cannot make the owner run something they have not read | [7](07-guardrails-and-security.md), [9](09-observability.md) | `/alert/<id>`, `for_alert` |
| 9 | The audit log records **who, what, result**, before and after the action, **never the output** | Incidents can be traced without turning the log into a place where secrets leak | [9](09-observability.md), [14](14-human-in-the-loop-and-governance.md) | `admin/audit.py` |
| 10 | **Dry run** by default; real runs only with `ADMIN_LIVE=1` | The first version cannot break anything | [12](12-evals-and-testing.md) | `Actions.dry_run` |
| 11 | Configuration and secrets come from environment variables | The public repo holds no keys | [7](07-guardrails-and-security.md) | `admin/__main__.py` |

### About "a full-power web terminal"

The first version of the real project did exactly what the owner asked: a full-power **web terminal** (a local PTY
running inside `tmux`, so the tab survives the phone losing signal). Every lock above still applied. The book's sample
chooses a **list of actions** for two reasons: it is safer for a beginner to copy, and it shows something often missed:
most midnight work is the same three or four actions. Grow into a terminal only when the list keeps getting longer, and
only once the locks, the log and the kill switch are proven by tests.

### What the kill switch does not do

The kill switch stops **new requests**. It does not stop a `restart` already running, does not revoke JWTs already
issued, and does not switch off the identity proxy. In a real incident you need all three: create the kill file, stop
the admin process, and revoke sessions at the identity proxy. Write those three steps into the runbook before you need
them.

## An incident during the build: the car that never came back

The Admin tab was built with agents. The work went to **an agent running in the cloud** (a remote environment that runs
unattended, [Chapter 13](13-unattended-agents.md)) with the instruction "finish, then open a PR". Midway, the session
hung. The container was reclaimed. **Nothing had been pushed.** All the work, tests included, was gone.

A blameless post-mortem:

| Question | Answer |
|---|---|
| What happened? | The remote agent kept all the work inside its container until the very end; the container was not durable |
| Why did nobody notice sooner? | Nothing flagged a session that had been silent too long; the person who delegated was not watching |
| Why was everything lost? | The instruction said only "push at the end"; there was no checkpoint along the way |
| What changed? | Re-run **locally**, with an instruction to commit and push **after every small step** with green tests; a `STUCK?` flag added to the Live Map ([Chapter 16](16-practice-project-ai-orchestration.md), Lab 3) |

The general lesson ([Chapter 4](04-multi-agent.md), [Chapter 11](11-reliability.md)): **delegated work is only safe
once intermediate results leave the worker**. For an agent, "leave" means a pushed commit, a file in durable storage, a
line in a log. An agent that has run for a long time without leaving anything outside is a delivery van with no delivery
note.

## How the agents were used

| Step | Who | Note |
|---|---|---|
| Write the request and the list of locks (table above) | A person | The agent suggested more; the person chose |
| Write tests first for guard, actions, audit | An agent, reviewed by a person | The tests are the contract ([Chapter 12](12-evals-and-testing.md)) |
| Write code until the tests pass | An agent | The `guard_bash.py` hook blocked dangerous commands during the work ([Chapter 8](08-hooks.md)) |
| Security review | A read-only `reviewer` subagent, then a person | Give the reviewer a list of classic bugs to look for, such as `alg: none` ([Chapter 3](03-defining-agents.md)) |
| Turn on `ADMIN_LIVE=1` on the real machine | A person | Never delegated to an agent ([Chapter 14](14-human-in-the-loop-and-governance.md)) |

The `alg: none` bug is worth knowing. A hastily written JWT check often reads the algorithm from the token's own header;
then a token with `"alg": "none"` and an empty signature is accepted (OWASP describes this bug). The sample code never
lets the token choose the algorithm, and has a test for exactly this bug (`test_alg_none_is_refused`). This is the kind
of bug to write into the review subagent's instructions in advance.

## Try it

```bash
cd code
python3 -m unittest tests.test_admin -v           # 10 tests, offline
```

A real run needs an identity proxy in front; to try it locally, sign a token yourself with `admin.guard.sign_hs256` and
send it in the `Authorization` header. Read `code/admin/__main__.py` for the list of environment variables. Never put
`ADMIN_JWT_SECRET` in the repo.

## The tests

| Test | What it proves |
|---|---|
| `GuardTest.test_identity_checks` | Missing token, bad signature, expired, wrong audience → 401; not on the allowlist → 403 |
| `GuardTest.test_alg_none_is_refused` | An unsigned token is refused |
| `GuardTest.test_kill_switch` | With the kill file present → 503, even with a valid token |
| `GuardTest.test_write_needs_origin_and_csrf` | Wrong Origin or missing CSRF → refused |
| `ActionsTest.test_tail_log_reads_last_lines_only_inside_folder` | Only the last 200 lines; `../`, absolute paths and hidden files are blocked |
| `ActionsTest.test_restart_only_allowlisted_and_dry_run` | Services not on the list are blocked; dry run by default |
| `ActionsTest.test_unknown_action_and_extra_args` | There is no "shell" action; unknown arguments are blocked |
| `ActionsTest.test_alert_maps_to_action_not_command` | An alert id maps to an action, never to a command |
| `ServerTest.test_end_to_end_with_audit` | The whole path over real HTTP; the log records the right sequence of results and no output |

## Pitfalls

- **Trusting a proxy header without checking**, for example `X-Forwarded-Email`. Anyone who can send a request to the
  internal port can forge that header. Check the signature at the origin.
- **Putting the command in the URL** for convenience (`/run?cmd=...`): every link becomes a command waiting for a click.
- **Writing output into the audit log**: application logs often hold tokens, e-mails and customer data.
- **Merging admin into the dashboard**: an XSS bug in the viewing page becomes the power to run commands.
- **Letting the agent switch on live mode**: a step that changes the real machine needs a person, and a line in the log.

## Sources

- OWASP Cross-Site Request Forgery Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
- OWASP JSON Web Token Cheat Sheet (the `none` algorithm, checking `aud` and `exp`): https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html
- RFC 7519, JSON Web Token: https://www.rfc-editor.org/rfc/rfc7519
- Claude Code `PreToolUse` hooks (blocking commands while an agent works): https://code.claude.com/docs/en/hooks
- Claude Code on the web, and the limits of remote environments: https://code.claude.com/docs/en/claude-code-on-the-web

## To write
- A web terminal variant (PTY + tmux) behind the same guard, for readers who want to go further.
- A concrete identity proxy configuration (one cloud service and one self-hosted proxy) checking RS256 JWTs via JWKS.
