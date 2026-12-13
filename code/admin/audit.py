"""Chapter 15: the hatch's logbook. One JSON line per attempt, allowed or not.

It records who, what, with which arguments, and the outcome; never the output (a log can contain secrets) and never
keystrokes. Write it before acting ("attempt") and after ("result"), so a crash in the middle still leaves a trace.
"""

from __future__ import annotations

import json
import time
from pathlib import Path


class Audit:
    def __init__(self, path: Path):
        self.path = Path(path)

    def write(self, **record) -> None:
        record = {"ts": round(time.time(), 3), **record}
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    def read(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]
