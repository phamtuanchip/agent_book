"""Chapter 1: the agent loop written by hand on the Messages API.

The car view: Claude is the driver, this file is a very small engine. The driver
looks (reads the context), decides (asks for a tool), the engine acts (runs the
tool), and the driver looks again, until the trip is over.

Run it (needs credentials: `ant auth login`, or set ANTHROPIC_API_KEY):

    pip install anthropic
    python code/examples/manual_loop.py "Which Markdown files are in chapters/?"

The single tool is read-only and cannot leave the folder it is given.
"""

from __future__ import annotations

import sys
from pathlib import Path

import anthropic

MODEL = "claude-opus-5-5"
MAX_TURNS = 10  # the speed limiter: never loop forever

TOOLS = [
    {
        "name": "list_files",
        "description": (
            "List the files in a folder of the project, one path per line. "
            "Use it to find out which files exist before answering."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "folder": {
                    "type": "string",
                    "description": "Folder relative to the project root, e.g. 'chapters'.",
                }
            },
            "required": ["folder"],
            "additionalProperties": False,
        },
        "strict": True,
    }
]


def list_files(root: Path, folder: str) -> tuple[str, bool]:
    """Run the tool. Returns (text, is_error). The fence: never leave `root`."""
    target = (root / folder).resolve()
    if root.resolve() not in (target, *target.parents):
        return f"Refused: {folder!r} is outside the project.", True
    if not target.is_dir():
        return f"No such folder: {folder!r}.", True
    names = sorted(str(p.relative_to(root)) for p in target.iterdir() if p.is_file())
    return "\n".join(names) or "(empty folder)", False


def run_agent(client, task: str, root: Path, max_turns: int = MAX_TURNS) -> str:
    """The loop. `client` is an anthropic.Anthropic (or a fake one in tests)."""
    messages = [{"role": "user", "content": task}]
    for _turn in range(max_turns):
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            system="You answer questions about a project. Use the tools; never guess file names.",
            tools=TOOLS,
            messages=messages,
            # If the model declines on safety grounds, let the API retry on a fallback model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        # Always keep the full assistant content (tool calls included) in the history.
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "tool_use":
            results = []
            for block in response.content:
                if block.type == "tool_use":
                    text, is_error = list_files(root, block.input.get("folder", ""))
                    results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": text,
                            "is_error": is_error,
                        }
                    )
            # All results of one turn go back together, in one user message.
            messages.append({"role": "user", "content": results})
            continue

        if response.stop_reason == "pause_turn":
            continue  # a server-side tool paused; send the history back to resume

        if response.stop_reason == "refusal":
            return "[the model declined this request]"

        # end_turn (done) or max_tokens (cut off): return the text we have.
        return "".join(b.text for b in response.content if b.type == "text")

    return f"[stopped: reached {max_turns} turns]"


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Which files are in the chapters folder?"
    print(run_agent(anthropic.Anthropic(), question, Path.cwd()))
