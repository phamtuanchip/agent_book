"""Chapter 10: measure "read less" on a real run. Same question, full CI log vs a grep excerpt.

Needs the `claude` CLI, signed in. Run from any empty folder:  python cost_ab.py --runs 3 --model haiku
Prints one line per run: turns, input tokens (incl. cache), output tokens, cost, and how many of the 3 failures
the answer named (the quality check: a cheaper run that misses a failure is not cheaper).
"""

from __future__ import annotations

import argparse
import json
import random
import subprocess

FAILS = {120: "test_invoice_rounding", 410: "test_login_redirect", 777: "test_export_csv_unicode"}


def make_log(path: str = "ci.log", n: int = 900) -> None:
    random.seed(1)
    lines = []
    for i in range(n):
        if i in FAILS:
            lines.append(f"tests/unit/test_mod{i % 37}.py::{FAILS[i]} FAILED")
            lines += [f"    frame {k}: at module_{k}.py line {random.randint(1, 400)}" for k in range(6)]
            lines.append(f"E   AssertionError: expected {random.randint(1, 99)} got {random.randint(100, 200)}")
        else:
            lines.append(f"tests/unit/test_mod{i % 37}.py::test_case_{i:04d} PASSED [{i * 100 // n:3d}%] "
                         f"duration={random.random():.3f}s worker=gw{i % 8} seed={random.randint(1, 10**9)}")
    open(path, "w").write("\n".join(lines) + "\n")
    excerpt = [l for i, l in enumerate(lines) if "FAILED" in l or any(
        "FAILED" in x for x in lines[max(0, i - 8):i + 1]) and not l.startswith("tests/")]
    open("excerpt.txt", "w").write("\n".join(excerpt) + "\n")


def run(prompt: str, model: str) -> dict:
    out = subprocess.run(["claude", "-p", "--model", model, "--output-format", "json",
                          "--tools", "Read", "--allowedTools", "Read", "--", prompt],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    u = d.get("usage", {})
    return {"turns": d.get("num_turns"),
            "input": u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
            + u.get("cache_creation_input_tokens", 0),
            "output": u.get("output_tokens", 0), "cost": d.get("total_cost_usd", 0.0),
            "found": sum(name in d.get("result", "") for name in FAILS.values())}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--model", default="haiku")
    args = parser.parse_args()
    make_log()
    asks = {"before": "Read ci.log and list every failing test with its error message, in at most 5 lines.",
            "after": "Read excerpt.txt (the FAILED lines of ci.log with context) and list every failing test "
                     "with its error message, in at most 5 lines."}
    for _ in range(args.runs):
        for label, prompt in asks.items():
            r = run(prompt, args.model)
            print(f"{label:6} turns {r['turns']} in {r['input']:>7} out {r['output']:>4} "
                  f"cost ${r['cost']:.4f} found {r['found']}/3")


if __name__ == "__main__":
    main()
