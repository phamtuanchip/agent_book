"""The platform's own contracts. Nothing in here imports a vendor SDK.

Keeping these types vendor-free is what makes the platform independent: a runner
for another harness or another model provider only has to implement `Runner`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Protocol


@dataclass(frozen=True)
class AgentSpec:
    """One vehicle in the catalogue: what the agent is and what it may do."""

    name: str
    description: str
    prompt: str
    tools: tuple[str, ...]
    model: str = "claude-opus-5-5"
    max_turns: int = 20
    max_budget_usd: float = 1.0
    effort: str = "medium"


@dataclass
class Job:
    """One booked trip."""

    id: str
    tenant: str
    agent: str
    prompt: str
    status: str = "queued"  # queued -> running -> succeeded | failed | timed_out | needs_approval -> merged


@dataclass
class Event:
    job_id: str
    kind: str  # e.g. job.queued, tool.called, tool.blocked, job.finished
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class RunResult:
    ok: bool
    text: str = ""
    cost_usd: float = 0.0
    turns: int = 0
    session_id: str | None = None
    error: str | None = None


Emit = Callable[[str, dict[str, Any]], None]


class Runner(Protocol):
    """A workshop bay: runs one agent on one task inside one working folder."""

    async def run(self, spec: AgentSpec, prompt: str, workdir: str, emit: Emit) -> RunResult:
        ...


RunnerFactory = Callable[[], Awaitable[Runner]]
