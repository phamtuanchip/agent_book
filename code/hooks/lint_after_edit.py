#!/usr/bin/env python3
"""Chapter 8: a PostToolUse hook that runs a checker after Edit/Write and reports, never blocks.

Register it with matcher "Edit|Write". The tool has already run when this fires; the hook only adds a note next to
the result so Claude sees the problem and fixes it in its next step. If the file is fine, it prints nothing (0 tokens).

Checker: `ruff check` when ruff is installed, otherwise Python's own compiler (syntax errors only). Other file types
are skipped. Add your own (eslint, shellcheck...) in CHECKERS.
"""

import json
import py_compile
import shutil
import subprocess
import sys
from pathlib import Path

MAX_REPORT = 2000          # keep the note short: it costs tokens every time it appears


def check_python(path: Path) -> str:
    if shutil.which("ruff"):
        done = subprocess.run(["ruff", "check", "--quiet", str(path)], capture_output=True, text=True, timeout=30)
        return done.stdout.strip() if done.returncode else ""
    try:
        py_compile.compile(str(path), doraise=True, cfile=None)
    except py_compile.PyCompileError as error:
        return str(error.msg).strip()
    return ""


CHECKERS = {".py": check_python}


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    path = Path(str(event.get("tool_input", {}).get("file_path", "")))
    checker = CHECKERS.get(path.suffix)
    if not checker or not path.is_file():
        return 0
    try:
        report = checker(path)
    except (OSError, subprocess.SubprocessError):
        return 0           # a broken checker must not break the agent
    if report:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": f"Checker found problems in {path.name}:\n{report[:MAX_REPORT]}",
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
