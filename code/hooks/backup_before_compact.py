#!/usr/bin/env python3
"""Chapter 8: a PreCompact hook that copies the transcript before Claude Code compacts it.

Compaction replaces older turns with a summary. The transcript file keeps them, but a copy taken at this moment is
an exact "before" snapshot you can diff, replay or archive. The hook never blocks and prints nothing: for PreCompact,
stdout becomes instructions for the summary, so a stray print would change it.

Destination: $AGENT_BACKUP_DIR, or ~/.agent-transcripts/. To ship copies to object storage, let another process
upload that folder (a timer running your cloud CLI's sync command): a hook should stay fast and local.
"""

import json
import os
import shutil
import sys
import time
from pathlib import Path


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    source = Path(str(event.get("transcript_path", "")))
    session = "".join(c for c in str(event.get("session_id", "unknown")) if c.isalnum() or c == "-")[:64]
    if not source.is_file():
        return 0
    target_dir = Path(os.environ.get("AGENT_BACKUP_DIR", Path.home() / ".agent-transcripts"))
    trigger = "manual" if event.get("trigger") == "manual" else "auto"
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target_dir / f"{session}-{time.strftime('%Y%m%dT%H%M%S')}-{trigger}.jsonl")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
