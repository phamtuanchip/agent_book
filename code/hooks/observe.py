#!/usr/bin/env python3
"""Chapter 8: an observer hook (the car's trip recorder).

Claude Code runs this command on lifecycle events and passes the event as JSON on
stdin. It appends one line per event to a JSONL log and prints nothing, so it costs
0 tokens. It never blocks: whatever happens, it exits 0.

Log location: $AGENT_EVENTS_LOG, or ~/.agent-events.jsonl.
"""

import json
import os
import sys
import time
from pathlib import Path

# Ids and names only: never prompts, tool inputs or messages, so the log holds nothing sensitive.
KEEP = ("session_id", "hook_event_name", "agent_id", "agent_type", "tool_name", "notification_type", "cwd")


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0  # never break the agent because of a bad event
    record = {"ts": round(time.time(), 3)}
    record.update({k: event[k] for k in KEEP if k in event})
    log = Path(os.environ.get("AGENT_EVENTS_LOG", Path.home() / ".agent-events.jsonl"))
    try:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
