#!/usr/bin/env python3
"""Chapter 7/8: a PreToolUse guard (the brake that does not depend on the driver).

Blocks a short list of dangerous shell commands. Exit code 2 tells Claude Code to stop
the tool call; the text on stderr is the reason the model reads. Any other command is
left to the normal permission rules (exit 0, no output).

A deny list is a seat belt, not a cage: a determined model can phrase a command another
way. Real isolation comes from the sandbox and the environment (Chapter 7).
"""

import json
import re
import sys

BLOCKED = [
    (re.compile(r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r"), "recursive force delete"),
    (re.compile(r"\bgit\s+push\b.*(--force|-f\b)"), "force push"),
    (re.compile(r"\bgit\s+push\b.*\b(main|master)\b"), "push to the main branch"),
    (re.compile(r"\bcurl\b[^|]*\|\s*(ba)?sh\b"), "piping a download into a shell"),
]


def check(command: str):
    for pattern, why in BLOCKED:
        if pattern.search(command):
            return why
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if event.get("tool_name") != "Bash":
        return 0
    reason = check(event.get("tool_input", {}).get("command", ""))
    if reason:
        print(f"Blocked by policy: {reason}. Ask the user to do this by hand.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
