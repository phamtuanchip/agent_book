"""One nightly run: lock, budget check, fixer agent on a fresh clone, branch, optional draft PR, one notification.

The schedule lives outside (cron, a systemd timer, a CI schedule): this script runs once and exits. Run from code/:

    python -m nightly.nightly --repo /path/or/url --task "Run the tests and fix what fails" --budget 5

Optional environment:
    NIGHTLY_WEBHOOK_URL   POST {"text": ...} here (a Slack incoming webhook accepts this shape); else print.
    GITHUB_TOKEN + --github owner/name   open a *draft* pull request for the branch the agent pushed.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
import urllib.request
from pathlib import Path
from typing import Callable

from garage.catalog import Catalog
from garage.dispatcher import BudgetExceeded, Dispatcher
from garage.ledger import Ledger
from garage.runners import ClaudeSDKRunner
from garage.workspace import GitWorkspace

AGENTS = Path(__file__).resolve().parent.parent / "garage" / "agents"
TENANT = "nightly"

Post = Callable[[str, dict, dict], dict]  # (url, json body, headers) -> json reply


def http_post(url: str, body: dict, headers: dict) -> dict:
    request = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(request, timeout=30) as reply:
        text = reply.read().decode() or "{}"
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"text": text}


class Lock:
    """A lock file so two runs never overlap (a slow night must not meet the next night)."""

    def __init__(self, path: Path, stale_after_s: float = 6 * 3600):
        self.path, self.stale_after_s = path, stale_after_s

    def __enter__(self):
        if self.path.exists() and time.time() - self.path.stat().st_mtime < self.stale_after_s:
            raise RuntimeError(f"another run holds {self.path}")
        self.path.write_text(str(os.getpid()))
        return self

    def __exit__(self, *exc):
        self.path.unlink(missing_ok=True)


def open_draft_pr(repo: str, branch: str, base: str, title: str, body: str, token: str, post: Post) -> str:
    """GitHub REST: POST /repos/{owner}/{repo}/pulls with draft=true. Returns the PR's web URL."""
    reply = post(f"https://api.github.com/repos/{repo}/pulls",
                 {"title": title, "head": branch, "base": base, "body": body, "draft": True},
                 {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    return reply.get("html_url", "")


def summary(job: dict, events: list[tuple[str, dict]], spent: float, budget: float, pr_url: str = "") -> str:
    """The one message a person reads in the morning. Never the agent's full output: a status, a cost, a link."""
    finished = next((d for k, d in reversed(events) if k == "job.finished"), {})
    branch = next((d.get("branch") for k, d in events if k == "approval.requested"), None)
    icon = {"needs_approval": "REVIEW", "succeeded": "OK", "failed": "FAILED", "timed_out": "TIMEOUT"}
    lines = [f"[nightly] {icon.get(job['status'], job['status'])}: job {job['id'][:8]} ({job['agent']})",
             f"cost ${finished.get('cost_usd', 0) or 0:.4f}, {finished.get('turns', 0)} turns; "
             f"spent ${spent:.2f} of ${budget:.2f}"]
    if branch:
        lines.append(f"branch {branch}" + (f" -> draft PR {pr_url}" if pr_url else " (no PR opened)"))
    if finished.get("error"):
        lines.append(f"error: {str(finished['error'])[:300]}")
    elif finished.get("text"):
        lines.append("agent says: " + finished["text"].strip().splitlines()[-1][:300])
    return "\n".join(lines)


def notify(text: str, post: Post, webhook: str | None) -> None:
    if webhook:
        post(webhook, {"text": text}, {})
    else:
        print(text)


async def run_nightly(repo: str, task: str, budget: float, db: str, workroot: str, runner=None,
                      github: str | None = None, base: str = "main", post: Post = http_post,
                      env: dict | None = None, timeout_s: float = 1800) -> str:
    env = os.environ if env is None else env
    ledger = Ledger(db)
    catalog = Catalog.from_folder(AGENTS)
    dispatcher = Dispatcher(ledger, catalog, runner or ClaudeSDKRunner(), workroot, tenant_budget_usd=budget,
                            job_timeout_s=timeout_s, workspace=GitWorkspace(repo))
    try:
        job = dispatcher.submit(TENANT, "fixer", task)
    except BudgetExceeded as error:  # out of fuel: say so, do not run
        text = f"[nightly] SKIPPED: {error}; spent ${ledger.spent(TENANT):.2f} of ${budget:.2f}"
        notify(text, post, env.get("NIGHTLY_WEBHOOK_URL"))
        return text
    await dispatcher.run_job(job)
    info, events = ledger.job(job.id), ledger.events(job.id)
    pr_url = ""
    branch = next((d.get("branch") for k, d in events if k == "approval.requested"), None)
    if branch and github and env.get("GITHUB_TOKEN"):
        pr_url = open_draft_pr(github, branch, base, f"nightly: {task[:60]}",
                               f"Opened by the nightly agent, job `{job.id}`. Review before merging.",
                               env["GITHUB_TOKEN"], post)
        ledger.add_event(job.id, "pr.opened", {"url": pr_url})
    text = summary(info, events, ledger.spent(TENANT), budget, pr_url)
    notify(text, post, env.get("NIGHTLY_WEBHOOK_URL"))
    return text


def main() -> None:
    parser = argparse.ArgumentParser(prog="nightly")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--task", default="Run the tests and fix what fails.")
    parser.add_argument("--budget", type=float, default=5.0, help="total USD for the 'nightly' tenant in this db")
    parser.add_argument("--db", default="nightly.sqlite3")
    parser.add_argument("--workroot", default="nightly-work")
    parser.add_argument("--github", help="owner/name: open a draft PR there (needs GITHUB_TOKEN)")
    parser.add_argument("--base", default="main")
    parser.add_argument("--timeout", type=float, default=1800)
    args = parser.parse_args()
    try:
        with Lock(Path(args.db).with_suffix(".lock")):
            asyncio.run(run_nightly(args.repo, args.task, args.budget, args.db, args.workroot,
                                    github=args.github, base=args.base, timeout_s=args.timeout))
    except RuntimeError as error:
        print(f"[nightly] not started: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
