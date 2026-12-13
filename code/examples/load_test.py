"""Chapter 19: how many Agent SDK sessions can one machine run at once? Measure, do not guess.

Starts N sessions at the same time (each is a Claude Code subprocess), each doing the same tiny read-only task, and
reports wall time, the slowest session, failures, cost, and the peak memory of all Claude Code processes together.
Linux only (reads /proc). Needs the SDK and a signed-in Claude Code:

    python examples/load_test.py --levels 1 4 8 --model haiku
"""

from __future__ import annotations

import argparse
import asyncio
import os
import tempfile
import time
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query


def claude_rss_mb() -> float:
    """Sum of resident memory of processes whose command line mentions 'claude' (the SDK's CLI subprocesses)."""
    total = 0
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        try:
            cmd = Path(f"/proc/{pid}/cmdline").read_bytes()
            if b"claude" not in cmd or b"load_test" in cmd:
                continue
            for line in Path(f"/proc/{pid}/status").read_text().splitlines():
                if line.startswith("VmRSS:"):
                    total += int(line.split()[1])
        except OSError:
            continue
    return total / 1024


async def one(workdir: str, model: str) -> tuple[bool, float, float]:
    start, ok, cost = time.monotonic(), False, 0.0
    options = ClaudeAgentOptions(tools=["Read"], allowed_tools=["Read"], permission_mode="dontAsk", cwd=workdir,
                                 model=model, max_turns=3, setting_sources=[], effort="low")
    try:
        async for m in query(prompt="Read note.txt and reply with the number in it, nothing else.", options=options):
            if isinstance(m, ResultMessage):
                ok, cost = (m.subtype == "success" and "42" in (m.result or "")), m.total_cost_usd or 0.0
    except Exception:  # noqa: BLE001
        ok = False
    return ok, time.monotonic() - start, cost


async def level(n: int, model: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        dirs = []
        for i in range(n):
            d = Path(tmp) / f"job{i}"
            d.mkdir()
            (d / "note.txt").write_text("The number is 42.\n")
            dirs.append(str(d))
        base = claude_rss_mb()  # other Claude processes already running on this machine
        peak, done = 0.0, False

        async def sample():
            nonlocal peak
            while not done:
                peak = max(peak, claude_rss_mb() - base)
                await asyncio.sleep(0.2)

        sampler = asyncio.create_task(sample())
        start = time.monotonic()
        results = await asyncio.gather(*(one(d, model) for d in dirs))
        wall = time.monotonic() - start
        done = True
        await sampler
    ok = sum(r[0] for r in results)
    return (f"N={n:<3} ok {ok}/{n}  wall {wall:5.1f}s  slowest {max(r[1] for r in results):5.1f}s  "
            f"cost ${sum(r[2] for r in results):.4f}  peak RSS {peak:6.0f} MB ({peak / n:4.0f} MB/session)")


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--levels", type=int, nargs="+", default=[1, 4, 8])
    parser.add_argument("--model", default="haiku")
    args = parser.parse_args()
    print(f"cpus {os.cpu_count()}")
    for n in args.levels:
        print(await level(n, args.model))


if __name__ == "__main__":
    asyncio.run(main())
