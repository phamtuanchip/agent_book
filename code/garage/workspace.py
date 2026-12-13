"""Exercise 1 and 6 (Chapter 19, Chapters 11, 13, 14): the job's workbench is a git branch, and a human merges it.

Before a run: clone the tenant's repository into the job folder and create the branch `garage/<job id>`.
After a run: if the agent changed anything, commit it and push the branch. Nothing is lost when a worker dies after
this point (the lesson of Chapter 15), and nothing reaches the main branch without a person.
Approval: `merge()` merges a pushed branch into the main branch, run only by the gateway's approve endpoint.

Git runs with an argument list (no shell) and a fixed identity, so a job cannot change who the commit is from.
"""

from __future__ import annotations

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

IDENTITY = ["-c", "user.name=garage", "-c", "user.email=garage@example.com"]

# Never committed from a job, whatever the tenant's .gitignore says: build junk and files that often hold secrets.
# (Found in the first live run: the agent ran the tests and the branch carried __pycache__/*.pyc.)
EXCLUDE = ["__pycache__/", "*.pyc", "node_modules/", ".venv/", ".env", ".env.*", "*.pem", "*.key", ".DS_Store"]


class WorkspaceError(RuntimeError):
    pass


def git(cwd: Path, *args: str) -> str:
    done = subprocess.run(["git", *IDENTITY, *args], cwd=cwd, capture_output=True, text=True, timeout=120)
    if done.returncode:
        raise WorkspaceError(f"git {args[0]} failed: {done.stderr.strip()[:300]}")
    return done.stdout.strip()


@dataclass
class GitWorkspace:
    remote: str                  # URL or path of the tenant's repository
    main_branch: str = "main"

    def branch(self, job_id: str) -> str:
        return f"garage/{job_id}"

    def prepare(self, job_id: str, workdir: Path) -> dict:
        workdir = Path(workdir)
        if any(workdir.iterdir()):
            raise WorkspaceError("workdir is not empty")
        git(workdir.parent, "clone", "--quiet", "--branch", self.main_branch, self.remote, str(workdir))
        git(workdir, "checkout", "--quiet", "-b", self.branch(job_id))
        (workdir / ".git" / "info").mkdir(exist_ok=True)
        with (workdir / ".git" / "info" / "exclude").open("a", encoding="utf-8") as fh:
            fh.write("\n".join(EXCLUDE) + "\n")
        return {"branch": self.branch(job_id), "base": git(workdir, "rev-parse", "--short", "HEAD")}

    def finish(self, job_id: str, workdir: Path, summary: str) -> dict:
        """Commit and push whatever the agent changed. Returns {"pushed": bool, ...}."""
        workdir = Path(workdir)
        git(workdir, "add", "--all")
        if not git(workdir, "status", "--porcelain"):
            return {"pushed": False, "reason": "no changes"}
        message = f"garage job {job_id}\n\n{summary[:2000]}"
        git(workdir, "commit", "--quiet", "-m", message)
        git(workdir, "push", "--quiet", "origin", self.branch(job_id))
        return {"pushed": True, "branch": self.branch(job_id), "commit": git(workdir, "rev-parse", "--short", "HEAD")}

    def merge(self, job_id: str) -> str:
        """Merge the job's branch into main on the remote. Called only after a human approved."""
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "merge"
            git(Path(tmp), "clone", "--quiet", "--branch", self.main_branch, self.remote, str(work))
            git(work, "fetch", "--quiet", "origin", self.branch(job_id))
            git(work, "merge", "--no-ff", "--quiet", "-m", f"Merge {self.branch(job_id)} (approved)", "FETCH_HEAD")
            git(work, "push", "--quiet", "origin", self.main_branch)
            return git(work, "rev-parse", "--short", "HEAD")
