"""Chapter 2: a first agent on the Claude Agent SDK (the "rolling chassis").

Same loop as manual_loop.py, but the SDK brings the engine, gearbox and controls:
built-in tools, permissions, context management, sessions, hooks.

Run it (Python 3.10+, credentials as in the SDK quickstart, e.g. ANTHROPIC_API_KEY):

    pip install claude-agent-sdk
    python code/examples/sdk_first_agent.py "Summarize what this repository is about"

The agent is read-only: it may Read, Glob and Grep, nothing else.
"""

from __future__ import annotations

import asyncio
import sys

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
    query,
)


def build_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        tools=["Read", "Glob", "Grep"],  # availability: the only built-ins the model sees
        allowed_tools=["Read", "Glob", "Grep"],  # permission: run them without asking
        permission_mode="dontAsk",  # anything else that would prompt is denied
        max_turns=15,  # speed limiter
        max_budget_usd=0.50,  # fuel cap for the whole trip, subagents included
        effort="low",  # a reading job does not need deep reasoning
    )


async def main(prompt: str) -> None:
    try:
        async for message in query(prompt=prompt, options=build_options()):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock):
                        print(f"  [tool] {block.name} {block.input}")
                    elif isinstance(block, TextBlock):
                        print(f"  [text] {block.text[:120]}")
            elif isinstance(message, ResultMessage):
                print(f"result: {message.subtype}, turns: {message.num_turns}")
                if message.subtype == "success":
                    print(message.result)
                if message.total_cost_usd is not None:
                    print(f"cost: ${message.total_cost_usd:.4f}")
    except Exception as error:  # query() raises after yielding an error result
        print(f"session ended with an error: {error}")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or "Summarize what this repository is about"))
