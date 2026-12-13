"""Exercise 8: an eval lane. Every agent in the catalogue that has `evals/<agent>.jsonl` is run on its cases, in a
fresh copy of `evals/<agent>/` (the fixture folder), through the same runner the platform uses in production.

    python -m garage eval --threshold 0.8      # exit code 1 if any agent falls below: wire it into CI

Grading reuses chapter 12's mini_eval (code-based checks). A change to an agent's prompt, tools or model goes
through this lane before it reaches a customer.
"""

from __future__ import annotations

import asyncio
import shutil
import sys
import tempfile
from pathlib import Path

from .catalog import Catalog
from .contracts import Runner

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "examples"))
import mini_eval  # noqa: E402

EVALS = Path(__file__).parent / "evals"


def agent_fn(runner: Runner, spec, fixtures: Path):
    def ask(task: str) -> tuple[str, float]:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            if fixtures.is_dir():
                shutil.copytree(fixtures, work)
            else:
                work.mkdir()
            result = asyncio.run(runner.run(spec, task, str(work), lambda kind, data: None))
            if not result.ok:
                raise RuntimeError(result.error or "run failed")
            return result.text, result.cost_usd
    return ask


def run_lane(catalog: Catalog, runner: Runner, evals: Path = EVALS, trials: int = 1) -> dict[str, dict]:
    report = {}
    for name in catalog.names():
        cases_file = evals / f"{name}.jsonl"
        if not cases_file.exists():
            continue
        cases = mini_eval.load_cases(str(cases_file))
        report[name] = mini_eval.run_eval(cases, agent_fn(runner, catalog.get(name), evals / name), trials)
    return report


def gate(report: dict[str, dict], threshold: float) -> list[str]:
    """Agents below the threshold. An empty list means the lane is green."""
    return [name for name, result in report.items() if result["pass_rate"] < threshold]
