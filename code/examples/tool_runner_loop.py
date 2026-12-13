"""Chapter 1: the same agent as manual_loop.py, with the SDK's Tool Runner (beta) driving the loop.

Compare the two files: here there is no `while`, no `stop_reason` check and no hand-built `tool_result`. The runner
does that. What stays yours: the tool itself, its fence, and the turn limit (`max_iterations`).

Needs credentials (ANTHROPIC_API_KEY or `ant auth login`):

    pip install anthropic
    python code/examples/tool_runner_loop.py "Which Markdown files are in chapters/?"
"""

from __future__ import annotations

import sys
from pathlib import Path

from anthropic import Anthropic, beta_tool
from anthropic.lib.tools import ToolError  # an expected refusal: sent to Claude with is_error, no stack trace

MODEL = "claude-opus-5-5"
ROOT = Path.cwd()


@beta_tool
def list_files(folder: str) -> str:
    """List the files in a folder of the project, one path per line.

    Use it to find out which files exist before answering.

    Args:
        folder: Folder relative to the project root, e.g. 'chapters'.
    """
    target = (ROOT / folder).resolve()
    if ROOT.resolve() not in (target, *target.parents):  # the same fence as in manual_loop.py
        raise ToolError(f"Refused: {folder!r} is outside the project.")
    if not target.is_dir():
        raise ToolError(f"No such folder: {folder!r}.")
    names = sorted(str(p.relative_to(ROOT)) for p in target.iterdir() if p.is_file())
    return "\n".join(names) or "(empty folder)"


def run_agent(client: Anthropic, task: str, max_turns: int = 10) -> str:
    runner = client.beta.messages.tool_runner(
        model=MODEL,
        max_tokens=16000,
        system="You answer questions about a project. Use the tools; never guess file names.",
        tools=[list_files],
        max_iterations=max_turns,  # the speed limiter, as in the hand-written loop
        messages=[{"role": "user", "content": task}],
    )
    final = runner.until_done()
    return "".join(block.text for block in final.content if block.type == "text")


if __name__ == "__main__":
    print(run_agent(Anthropic(), " ".join(sys.argv[1:]) or "Which Markdown files are in chapters/?"))
