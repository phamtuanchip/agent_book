"""Workshop bays. Each runner adapts one harness to the platform's `Runner` contract.

- ClaudeSDKRunner: the Claude Agent SDK (Claude Code's harness as a library).
- ScriptedRunner: a fake bay for tests and demos; it never calls a model.

To run on another harness or provider, write one more class with the same `run`.
"""

from __future__ import annotations

from typing import Any

from .contracts import AgentSpec, Emit, RunResult
from .policy import make_pre_tool_use_hook, make_subagent_hooks


class ClaudeSDKRunner:
    def build_options(self, spec: AgentSpec, workdir: str, emit: Emit):
        # Imported here so the rest of the platform works without the SDK installed.
        from claude_agent_sdk import ClaudeAgentOptions, HookMatcher

        sub_start, sub_stop = make_subagent_hooks(emit)
        return ClaudeAgentOptions(
            system_prompt=spec.prompt,
            model=spec.model,
            tools=list(spec.tools),  # the only built-ins this agent can see
            allowed_tools=list(spec.tools),  # and they run without a prompt
            permission_mode="dontAsk",  # nobody is there to approve: deny the rest
            cwd=workdir,  # one folder per job
            setting_sources=[],  # do not load CLAUDE.md or settings from the host
            env={"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},  # no memory leaking across tenants
            max_turns=spec.max_turns,
            max_budget_usd=spec.max_budget_usd,
            effort=spec.effort,
            hooks={
                "PreToolUse": [HookMatcher(hooks=[make_pre_tool_use_hook(emit)])],
                "SubagentStart": [HookMatcher(hooks=[sub_start])],  # exercise 7: the live agent tree
                "SubagentStop": [HookMatcher(hooks=[sub_stop])],
            },
        )

    async def run(self, spec: AgentSpec, prompt: str, workdir: str, emit: Emit) -> RunResult:
        from claude_agent_sdk import ResultMessage, query

        result = None
        try:
            async for message in query(prompt=prompt, options=self.build_options(spec, workdir, emit)):
                if isinstance(message, ResultMessage):
                    result = RunResult(
                        ok=message.subtype == "success" and not message.is_error,
                        text=message.result or "",
                        cost_usd=message.total_cost_usd or 0.0,
                        turns=message.num_turns,
                        session_id=message.session_id,
                        error=None if message.subtype == "success" else message.subtype,
                    )
        except Exception as error:
            # query() raises after yielding an error result (e.g. error_max_turns);
            # keep that result. With no result at all, the process itself failed.
            if result is None:
                return RunResult(ok=False, error=str(error))
        return result or RunResult(ok=False, error="no result message")


class ScriptedRunner:
    """Replays a script: a list of tool calls and a final answer. For tests and demos."""

    def __init__(self, tool_calls: list[dict[str, Any]] | None = None, answer: str = "done",
                 cost_usd: float = 0.01, fail: str | None = None):
        self.tool_calls = tool_calls or []
        self.answer = answer
        self.cost_usd = cost_usd
        self.fail = fail
        self.active = 0
        self.peak = 0

    async def run(self, spec: AgentSpec, prompt: str, workdir: str, emit: Emit) -> RunResult:
        import asyncio

        self.active += 1
        self.peak = max(self.peak, self.active)
        try:
            hook = make_pre_tool_use_hook(emit)
            for call in self.tool_calls:
                if call["tool_name"] not in spec.tools:
                    emit("tool.blocked", {"tool": call["tool_name"], "reason": "not in agent's tools"})
                    continue
                await hook({"hook_event_name": "PreToolUse", **call}, None, None)
                await asyncio.sleep(0)
            if self.fail:
                raise RuntimeError(self.fail)
            return RunResult(ok=True, text=self.answer, cost_usd=self.cost_usd,
                             turns=len(self.tool_calls) + 1)
        finally:
            self.active -= 1
