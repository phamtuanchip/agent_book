"""The dispatcher: books trips, checks the fuel budget, runs a bounded number at once."""

from __future__ import annotations

import asyncio
from pathlib import Path

from .catalog import Catalog
from .contracts import Job, Runner
from .ledger import Ledger


class BudgetExceeded(RuntimeError):
    pass


class Dispatcher:
    def __init__(self, ledger: Ledger, catalog: Catalog, runner: Runner, workroot: str | Path,
                 max_concurrency: int = 4, tenant_budget_usd: float = 10.0):
        self.ledger = ledger
        self.catalog = catalog
        self.runner = runner
        self.workroot = Path(workroot)
        self.slots = asyncio.Semaphore(max_concurrency)
        self.tenant_budget_usd = tenant_budget_usd

    def submit(self, tenant: str, agent: str, prompt: str) -> Job:
        spec = self.catalog.get(agent)  # unknown agent -> CatalogError
        # Refuse a trip if the worst case would exceed the tenant's budget.
        if self.ledger.spent(tenant) + spec.max_budget_usd > self.tenant_budget_usd:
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
                result = await self.runner.run(spec, job.prompt, str(workdir), emit)
            except Exception as error:  # a crashed bay must not crash the dealership
                self.ledger.set_status(job.id, "failed")
                emit("job.finished", {"ok": False, "error": str(error)})
                return
            self.ledger.record_cost(job.id, job.tenant, result.cost_usd)
            self.ledger.set_status(job.id, "succeeded" if result.ok else "failed")
            emit("job.finished", {
                "ok": result.ok, "error": result.error, "cost_usd": result.cost_usd,
                "turns": result.turns, "session_id": result.session_id, "text": result.text[:2000],
            })

    async def run_all(self, jobs: list[Job]) -> None:
        await asyncio.gather(*(self.run_job(job) for job in jobs))
