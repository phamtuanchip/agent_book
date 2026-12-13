"""The dispatcher: books trips, checks the fuel budget, runs a bounded number at once."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Protocol

from .catalog import Catalog
from .contracts import Job, Runner
from .ledger import Ledger


class BudgetExceeded(RuntimeError):
    pass


class Workspace(Protocol):
    """Optional: prepares the job folder before a run and saves its changes after (see workspace.py)."""

    def prepare(self, job_id: str, workdir: Path) -> dict: ...
    def finish(self, job_id: str, workdir: Path, summary: str) -> dict: ...


class Dispatcher:
    def __init__(self, ledger: Ledger, catalog: Catalog, runner: Runner, workroot: str | Path,
                 max_concurrency: int = 4, tenant_budget_usd: float = 10.0,
                 job_timeout_s: float = 1800, workspace: Workspace | None = None):
        self.ledger = ledger
        self.catalog = catalog
        self.runner = runner
        self.workroot = Path(workroot)
        self.slots = asyncio.Semaphore(max_concurrency)
        self.tenant_budget_usd = tenant_budget_usd
        self.job_timeout_s = job_timeout_s
        self.workspace = workspace

    def submit(self, tenant: str, agent: str, prompt: str) -> Job:
        spec = self.catalog.get(agent)  # unknown agent -> CatalogError
        # Refuse a trip if the worst case would exceed the tenant's budget: money already spent, plus the caps of
        # jobs still queued or running (reserved), plus this job's cap. Without the reservation, ten jobs submitted
        # at once would each see the same "spent so far" and all pass.
        reserved = sum(self.catalog.get(a).max_budget_usd for _, t, a, status in self.ledger.jobs()
                       if t == tenant and status in ("queued", "running"))
        if self.ledger.spent(tenant) + reserved + spec.max_budget_usd > self.tenant_budget_usd:
            raise BudgetExceeded(f"tenant {tenant!r} has no budget left for {agent!r}")
        job = self.ledger.create_job(tenant, agent, prompt)
        self.ledger.add_event(job.id, "job.queued", {"agent": agent})
        return job

    async def run_job(self, job: Job) -> None:
        spec = self.catalog.get(job.agent)
        workdir = self.workroot / job.tenant / job.id
        workdir.mkdir(parents=True, exist_ok=True)

        def emit(kind: str, data: dict) -> None:
            self.ledger.add_event(job.id, kind, data)

        async with self.slots:
            self.ledger.set_status(job.id, "running")
            emit("job.started", {"workdir": str(workdir)})
            try:
                if self.workspace:
                    emit("workspace.prepared", self.workspace.prepare(job.id, workdir))
                result = await asyncio.wait_for(self.runner.run(spec, job.prompt, str(workdir), emit),
                                                timeout=self.job_timeout_s)
            except asyncio.TimeoutError:  # exercise 2: a wall clock, whatever the model is doing
                self.ledger.set_status(job.id, "timed_out")
                emit("job.timeout", {"after_s": self.job_timeout_s})
                return
            except Exception as error:  # a crashed bay must not crash the dealership
                self.ledger.set_status(job.id, "failed")
                emit("job.finished", {"ok": False, "error": str(error)})
                return
            self.ledger.record_cost(job.id, job.tenant, result.cost_usd)
            status = "succeeded" if result.ok else "failed"
            if result.ok and self.workspace:
                try:
                    saved = self.workspace.finish(job.id, workdir, result.text)
                except Exception as error:  # noqa: BLE001
                    saved = {"pushed": False, "reason": str(error)}
                    status = "failed"
                emit("workspace.saved", saved)
                if saved.get("pushed"):
                    status = "needs_approval"   # exercise 6: a person merges it
                    emit("approval.requested", {"branch": saved["branch"]})
            self.ledger.set_status(job.id, status)
            emit("job.finished", {
                "ok": result.ok, "error": result.error, "cost_usd": result.cost_usd,
                "turns": result.turns, "session_id": result.session_id, "text": result.text[:2000],
            })

    async def run_all(self, jobs: list[Job]) -> None:
        await asyncio.gather(*(self.run_job(job) for job in jobs))
