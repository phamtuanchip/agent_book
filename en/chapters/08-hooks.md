# 8. Hooks

**Status:** Draft · **Goal:** the reader uses hooks for observability and policy without burning tokens.

> **In the car.** Hooks are the sensors and interlocks wired into the car: the event recorder that notes every brake
> and turn, the interlock that will not start the engine without a seat belt, the chime when a door is open. They work
> whatever the driver thinks, and they cost no fuel unless they flash a message the driver must read.

## What a hook is

A hook is **your code, run by the harness, at a lifecycle event**. In Claude Code a hook is usually a shell command
configured in `settings.json`; in the Agent SDK it is a Python or TypeScript callback
([Claude Code hooks](https://code.claude.com/docs/en/hooks), [SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks)).

Common events:

| Event | Fires | Typical use |
|---|---|---|
| `SessionStart` | A session starts or resumes | Log, inject a little context |
| `UserPromptSubmit` | A prompt is submitted | Add context, block a prompt |
| `PreToolUse` | Before a tool runs | **Policy**: allow, deny, ask, modify |
| `PostToolUse` | After a tool returns | Audit, lint after an edit |
| `SubagentStart` / `SubagentStop` | A subagent starts / ends | Track the agent tree |
| `PreCompact` | Before compaction | Archive the full transcript |
| `Stop` | The agent finishes its turn | Check the result, notify |
| `SessionEnd` | A session ends | Clean up |

Claude Code and the TypeScript SDK have more events; the Python SDK supports a subset (check the table in
[SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks) for your version).

## Cost: zero tokens, unless you speak

Hooks run in your process, outside the model's context. They cost **0 tokens** unless their output is fed back to the
model: extra context from `SessionStart` or `UserPromptSubmit`, or a block reason from `PreToolUse`. Keep the output
empty or one line.

## The input a hook receives

Claude Code passes the event as JSON on stdin. Common fields include `session_id`, `transcript_path`, `cwd`,
`permission_mode` and `hook_event_name`; inside a subagent, `agent_id` and `agent_type` are added; `PreToolUse` adds
`tool_name`, `tool_input` and `tool_use_id`. Example:

```json
{
  "session_id": "abc123",
  "transcript_path": "/home/user/.claude/projects/.../transcript.jsonl",
  "cwd": "/home/user/my-project",
  "hook_event_name": "PreToolUse",
  "tool_name": "Bash",
  "tool_input": { "command": "npm test" },
  "tool_use_id": "toolu_01ABC..."
}
```

Exit codes: `0` success (JSON on stdout is applied); `2` blocking error (on events that can block, the action stops and
stderr goes back as the reason); anything else is a non-blocking error and the action proceeds. **To enforce a policy,
use exit 2** (or JSON with `permissionDecision: "deny"`).

## Example 1: a zero-token observer (the trip recorder)

[`code/hooks/observe.py`](../../code/hooks/observe.py) appends one JSON line per event and prints nothing:

```python
KEEP = ("session_id", "hook_event_name", "agent_id", "agent_type", "tool_name", "cwd")

event = json.load(sys.stdin)
record = {"ts": round(time.time(), 3), **{k: event[k] for k in KEEP if k in event}}
with open(log_path, "a") as fh:
    fh.write(json.dumps(record) + "\n")
sys.exit(0)        # never block, never print
```

It keeps IDs and names only: no prompts, no tool inputs, so the log holds nothing sensitive. This is Lab 1 of the
practice project (Chapter 16) and the raw feed of a dashboard (Chapter 9).

## Example 2: a brake (PreToolUse guard)

[`code/hooks/guard_bash.py`](../../code/hooks/guard_bash.py) blocks recursive force deletes, force pushes, pushes to
`main` and `curl | sh`:

```python
reason = check(event.get("tool_input", {}).get("command", ""))
if reason:
    print(f"Blocked by policy: {reason}. Ask the user to do this by hand.", file=sys.stderr)
    sys.exit(2)
```

## Registering them

`.claude/settings.json` (project) — full file in
[`code/hooks/settings.example.json`](../../code/hooks/settings.example.json):

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash",
        "hooks": [ { "type": "command",
                     "command": "python3 \"$CLAUDE_PROJECT_DIR\"/code/hooks/guard_bash.py" } ] }
    ],
    "SubagentStart": [
      { "hooks": [ { "type": "command",
                     "command": "python3 \"$CLAUDE_PROJECT_DIR\"/code/hooks/observe.py" } ] }
    ]
  }
}
```

The `matcher` filters by tool name (`Bash`, `Write|Edit`, `mcp__shop__.*`).

## The same in the Agent SDK

```python
from claude_agent_sdk import ClaudeAgentOptions, HookMatcher

async def protect_env_files(input_data, tool_use_id, context):
    path = input_data["tool_input"].get("file_path", "")
    if path.split("/")[-1].lower() == ".env":
        return {"hookSpecificOutput": {
            "hookEventName": input_data["hook_event_name"],
            "permissionDecision": "deny",
            "permissionDecisionReason": "Cannot modify .env files",
        }}
    return {}

options = ClaudeAgentOptions(
    hooks={"PreToolUse": [HookMatcher(matcher="Write|Edit", hooks=[protect_env_files])]}
)
```

(Adapted from the [SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks) page.) Note the docs' own warning: this
matcher does not see a `.env` written by a `Bash` command, which is why the sandbox matters (Chapter 7).

## Testing hooks

Hooks are small programs: test them like programs. [`code/tests/test_hooks.py`](../../code/tests/test_hooks.py) feeds JSON
on stdin and checks exit codes, stderr and the log line, including "bad input never fails" and "no prompt text is
logged".

## Hook security

- Hooks run **with your user's rights** and see every tool input. Review third-party hooks (from plugins, from a
  cloned repo) as you would review a script you are about to run.
- A slow hook slows every tool call. Keep it fast, or use the SDK's async hooks for background work.
- A hook that crashes should fail **open** for observers and **closed** for policy (`on_failure="block"` in the SDK's
  `HookMatcher`).

## To write
- A `PostToolUse` hook that runs the linter after `Edit` and reports only failures.
- A `PreCompact` hook that archives the transcript to object storage.
