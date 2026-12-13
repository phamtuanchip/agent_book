"""Exercise 9 (Chapter 19, Chapter 18): a second bay. The same Runner contract on Claude Managed Agents (beta).

Calls are copied from the official Managed Agents quickstart (client.beta.agents.create, client.beta.environments.create,
client.beta.sessions.create, client.beta.sessions.events.stream / send) and the tools page (agent_toolset_20260401 with
default_config disabled and only the spec's tools enabled). Checked against `anthropic` 2.20.0 offline, with a fake
client in the tests; not run live in the book's session (no API key). Managed Agents is a beta feature.

Differences from ClaudeSDKRunner that the platform must know about:
- The agent runs in Anthropic's cloud sandbox, not in `workdir`; files go in and out through the API (Files API,
  GitHub access), not through the local folder.
- The platform's PreToolUse policy hook does not run there: use the environment's networking limits and Managed
  Agents permission policies instead, and keep tools minimal (Chapter 7).
- The session stream does not give a dollar cost; cost_usd is reported as 0 here and must come from usage reporting.
"""

from __future__ import annotations

import asyncio
from typing import Any

from .contracts import AgentSpec, Emit, RunResult

TOOLSET = "agent_toolset_20260401"
TOOL_NAMES = {"Bash": "bash", "Read": "read", "Write": "write", "Edit": "edit", "Glob": "glob", "Grep": "grep",
              "WebFetch": "web_fetch", "WebSearch": "web_search"}


def toolset_for(spec: AgentSpec) -> dict:
    """Everything off, then only the spec's tools on: least privilege in the vendor's vocabulary."""
    unknown = [t for t in spec.tools if t not in TOOL_NAMES]
    if unknown:
        raise ValueError(f"no Managed Agents equivalent for {unknown}")
    return {"type": TOOLSET, "default_config": {"enabled": False},
            "configs": [{"name": TOOL_NAMES[t], "enabled": True} for t in spec.tools]}


class ManagedAgentsRunner:
    def __init__(self, client: Any = None, networking: dict | None = None):
        if client is None:
            from anthropic import Anthropic   # imported here so the platform works without the SDK
            client = Anthropic()
        self.client = client
        self.networking = networking or {"type": "limited", "allow_package_managers": True}
        self.agents: dict[str, str] = {}      # spec name -> agent id, so jobs reuse one agent definition
        self.environment_id: str | None = None

    def _agent_id(self, spec: AgentSpec) -> str:
        if spec.name not in self.agents:
            agent = self.client.beta.agents.create(name=spec.name, model=spec.model, system=spec.prompt,
                                                   tools=[toolset_for(spec)])
            self.agents[spec.name] = agent.id
        return self.agents[spec.name]

    def _environment_id(self) -> str:
        if self.environment_id is None:
            env = self.client.beta.environments.create(name="garage", config={"type": "cloud",
                                                                               "networking": self.networking})
            self.environment_id = env.id
        return self.environment_id

    def _run_sync(self, spec: AgentSpec, prompt: str, emit: Emit) -> RunResult:
        session = self.client.beta.sessions.create(agent=self._agent_id(spec), environment_id=self._environment_id(),
                                                   title=f"garage {spec.name}")
        emit("runner.session", {"provider": "managed-agents", "session_id": session.id})
        text, turns = [], 0
        with self.client.beta.sessions.events.stream(session.id) as stream:
            self.client.beta.sessions.events.send(session.id, events=[
                {"type": "user.message", "content": [{"type": "text", "text": prompt}]}])
            for event in stream:
                if event.type == "agent.message":
                    turns += 1
                    text += [b.text for b in event.content if b.type == "text"]
                elif event.type == "agent.tool_use":
                    emit("tool.called", {"tool": event.name})
                elif event.type == "session.status_idle":
                    break
        return RunResult(ok=True, text="".join(text), cost_usd=0.0, turns=turns, session_id=session.id)

    async def run(self, spec: AgentSpec, prompt: str, workdir: str, emit: Emit) -> RunResult:
        # The client is synchronous; keep the dispatcher's loop free by running it in a thread.
        return await asyncio.to_thread(self._run_sync, spec, prompt, emit)
