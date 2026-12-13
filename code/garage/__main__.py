"""Command line: python -m garage run --tenant demo --agent reader "Summarize README.md"

Uses the Claude Agent SDK runner unless --fake is given (no model calls, for a dry run).
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from .catalog import Catalog
from .dispatcher import Dispatcher
from .ledger import Ledger
from .workspace import GitWorkspace
from .runners import ClaudeSDKRunner, ScriptedRunner

HERE = Path(__file__).parent


def main() -> None:
    parser = argparse.ArgumentParser(prog="garage")
    parser.add_argument("command", choices=["agents", "run", "report", "eval"])
    parser.add_argument("prompt", nargs="?", default="")
    parser.add_argument("--tenant", default="demo")
    parser.add_argument("--agent", default="reader")
    parser.add_argument("--db", default="garage.sqlite3")
    parser.add_argument("--workroot", default="garage-work")
    parser.add_argument("--fake", action="store_true", help="use a scripted runner, no model calls")
    parser.add_argument("--repo", help="git URL or path: clone it into the job folder, push changes to a branch")
    parser.add_argument("--threshold", type=float, default=0.8, help="eval: minimum pass rate per agent")
    parser.add_argument("--timeout", type=float, default=1800, help="wall-clock limit per job, seconds")
    args = parser.parse_args()

    catalog = Catalog.from_folder(HERE / "agents")
    if args.command == "agents":
        for name in catalog.names():
            print(f"{name:12} {catalog.get(name).description}")
        return

    if args.command == "eval":  # exercise 8: the eval lane, for CI
        from .eval_lane import gate, run_lane
        runner = ScriptedRunner(answer="fake") if args.fake else ClaudeSDKRunner()
        report = run_lane(catalog, runner)
        for name, result in report.items():
            print(f"{name:10} pass {result['pass_rate']:.0%}  ${result['cost_per_case_usd']:.4f}/case  "
                  f"median {result['median_seconds']}s")
            for row in result["rows"]:
                if not row["ok"]:
                    print(f"  FAIL {row['case']}: {row['answer'][:160]!r}")
        failing = gate(report, args.threshold)
        if failing:
            raise SystemExit(f"below {args.threshold:.0%}: {', '.join(failing)}")
        return

    ledger = Ledger(args.db)
    if args.command == "report":  # chapter 10: cost per job, by agent and day
        print(f"{'day':10} {'agent':10} {'jobs':>4} {'failed':>6} {'total $':>9} {'mean $':>8}")
        for r in ledger.cost_report():
            print(f"{r['day']:10} {r['agent']:10} {r['jobs']:>4} {r['failed']:>6} "
                  f"{r['cost_usd']:>9.4f} {r['mean_cost_usd']:>8.4f}")
        return
    runner = ScriptedRunner([{"tool_name": "Read", "tool_input": {"file_path": "README.md"}}]) \
        if args.fake else ClaudeSDKRunner()
    workspace = GitWorkspace(args.repo) if args.repo else None
    dispatcher = Dispatcher(ledger, catalog, runner, args.workroot, job_timeout_s=args.timeout, workspace=workspace)
    job = dispatcher.submit(args.tenant, args.agent, args.prompt)
    asyncio.run(dispatcher.run_job(job))
    for kind, data in ledger.events(job.id):
        print(f"{kind:14} {data}")
    print(f"status: {ledger.status(job.id)}  tenant spend: ${ledger.spent(args.tenant):.4f}")


if __name__ == "__main__":
    main()
