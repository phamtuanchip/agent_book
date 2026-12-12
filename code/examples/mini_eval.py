"""Chapter 12: a tiny eval harness (the test track).

An eval is a fixed set of tasks with a way to grade each answer. Run it before and
after a change (prompt, model, tool, effort) and compare pass rate, cost and time.

`agent` is any function: task text -> (answer, cost_usd). Plug in run_agent from
manual_loop.py, a garage Runner, or a fake for testing the harness itself.
"""

from __future__ import annotations

import json
import re
import statistics
import time
from dataclasses import dataclass
from typing import Callable


@dataclass
class Case:
    id: str
    task: str
    must_contain: list[str]          # simple code-based grading: required facts
    must_not_contain: list[str]      # and forbidden ones (e.g. invented file names)


def grade(case: Case, answer: str) -> bool:
    text = answer.lower()
    return all(s.lower() in text for s in case.must_contain) and not any(
        re.search(re.escape(s.lower()), text) for s in case.must_not_contain
    )


def run_eval(cases: list[Case], agent: Callable[[str], tuple[str, float]], trials: int = 1) -> dict:
    rows = []
    for case in cases:
        for trial in range(trials):          # agents are not deterministic: repeat
            start = time.monotonic()
            try:
                answer, cost = agent(case.task)
                ok = grade(case, answer)
            except Exception as error:       # a crash is a failed case, not a crashed eval
                answer, cost, ok = f"[error] {error}", 0.0, False
            rows.append({"case": case.id, "trial": trial, "ok": ok, "cost_usd": cost,
                         "seconds": round(time.monotonic() - start, 3), "answer": answer[:500]})
    return {
        "pass_rate": sum(r["ok"] for r in rows) / len(rows),
        "cost_per_case_usd": statistics.mean(r["cost_usd"] for r in rows),
        "median_seconds": statistics.median(r["seconds"] for r in rows),
        "rows": rows,
    }


def load_cases(path: str) -> list[Case]:
    with open(path, encoding="utf-8") as fh:
        return [Case(**json.loads(line)) for line in fh if line.strip()]
