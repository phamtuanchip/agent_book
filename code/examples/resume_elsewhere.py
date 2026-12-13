"""Chapter 11: continue a session on "another machine" from a SQLiteSessionStore.

Each run gets its own CLAUDE_CONFIG_DIR, so the second run has no local transcript at all: whatever it remembers
came from the store. Needs the Claude Agent SDK and a signed-in Claude Code. Run from code/:

    python examples/resume_elsewhere.py /tmp/hostA store.sqlite3 /tmp/work "Remember the code word maple-42. Reply OK."
    python examples/resume_elsewhere.py /tmp/hostB store.sqlite3 /tmp/work "What was the code word?" <session_id>

The working directory must be the same path on both hosts: the store is keyed by project, derived from it.
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query  # noqa: E402

from garage.session_store import SQLiteSessionStore  # noqa: E402


async def turn(host: str, db: str, work: str, prompt: str, resume: str | None = None) -> None:
    options = ClaudeAgentOptions(
        model="haiku", tools=[], cwd=work, setting_sources=[], max_turns=2,
        session_store=SQLiteSessionStore(db),  # mirror every batch of the transcript to the shared store
        resume=resume,                         # on the second host: load it back from there
        env={"CLAUDE_CONFIG_DIR": host, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},
    )
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, ResultMessage):
            print(f"session {message.session_id}  cost ${message.total_cost_usd:.4f}  answer {message.result!r}")


if __name__ == "__main__":
    asyncio.run(turn(*sys.argv[1:6]))
