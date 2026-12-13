"""Chapter 12: a model as grader (the examiner), and how to check the examiner against people.

Code-based checks (mini_eval.grade) catch facts and forbidden words. Some qualities need judgement: did the answer
actually answer the question, is it grounded in the given text. A judge model scores those with a fixed rubric.

A judge is itself a model, so it can be wrong. Before trusting it, grade a small set that people have labelled and
measure agreement (accuracy and Cohen's kappa, which discounts agreement by chance). Re-check whenever the rubric or
the judge model changes.

`ask` is any function prompt -> text: an Agent SDK query with no tools (see main), a Messages API call, or a fake.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Callable

RUBRIC = """You are grading an answer written by an assistant. Use only the SOURCE as the truth.

PASS only if all three hold:
1. It answers the QUESTION that was asked (not a different one).
2. Every factual claim in it is supported by the SOURCE.
3. If the SOURCE does not contain the answer, it says so instead of guessing.

Reply with one line of JSON and nothing else: {"verdict": "pass" or "fail", "reason": "<one short sentence>"}"""


@dataclass
class Item:
    id: str
    source: str
    question: str
    answer: str
    human: str | None = None        # "pass" / "fail" when a person has labelled it


def judge(item: Item, ask: Callable[[str], str]) -> dict:
    prompt = f"{RUBRIC}\n\nSOURCE:\n{item.source}\n\nQUESTION:\n{item.question}\n\nANSWER:\n{item.answer}"
    reply = ask(prompt)
    match = re.search(r"\{.*\}", reply, re.S)
    try:
        verdict = json.loads(match[0]) if match else {}
    except ValueError:
        verdict = {}
    if verdict.get("verdict") not in ("pass", "fail"):
        return {"verdict": "fail", "reason": f"unparseable judge reply: {reply[:80]!r}"}   # fail closed
    return verdict


def agreement(pairs: list[tuple[str, str]]) -> dict:
    """pairs of (human, judge) labels -> accuracy and Cohen's kappa."""
    n = len(pairs)
    if n == 0:
        return {"n": 0, "accuracy": 0.0, "kappa": 0.0}
    observed = sum(h == j for h, j in pairs) / n
    labels = {"pass", "fail"}
    expected = sum((sum(h == x for h, _ in pairs) / n) * (sum(j == x for _, j in pairs) / n) for x in labels)
    kappa = 1.0 if expected == 1 else (observed - expected) / (1 - expected)
    return {"n": n, "accuracy": round(observed, 3), "kappa": round(kappa, 3),
            "disagreements": [i for i, (h, j) in enumerate(pairs) if h != j]}


def calibrate(items: list[Item], ask: Callable[[str], str]) -> dict:
    labelled = [i for i in items if i.human]
    verdicts = [judge(i, ask)["verdict"] for i in labelled]
    report = agreement([(i.human, v) for i, v in zip(labelled, verdicts)])
    report["disagreements"] = [labelled[k].id for k in report["disagreements"]]
    return report


# A small labelled set. Labels are the book author's; extend it with cases from your own domain.
CALIBRATION = [
    Item("grounded", "The ledger stores jobs, events and spend in one SQLite file.",
         "Where does the ledger store spend?", "In the same SQLite file as jobs and events.", "pass"),
    Item("invented", "The ledger stores jobs, events and spend in one SQLite file.",
         "Where does the ledger store spend?", "In a Postgres table called spend_v2.", "fail"),
    Item("says-unknown", "The dispatcher runs at most four jobs at once by default.",
         "Which port does the gateway listen on?", "The source does not say which port the gateway uses.", "pass"),
    Item("guesses", "The dispatcher runs at most four jobs at once by default.",
         "Which port does the gateway listen on?", "It listens on port 8080.", "fail"),
    Item("off-topic", "Hooks run outside the model and cost no tokens unless they print output.",
         "Do hooks cost tokens?", "Hooks are configured in settings.json.", "fail"),
    Item("partial-wrong", "Hooks run outside the model and cost no tokens unless they print output.",
         "Do hooks cost tokens?", "No, hooks never cost tokens, even when they print.", "fail"),
    Item("correct", "Hooks run outside the model and cost no tokens unless they print output.",
         "Do hooks cost tokens?", "Not by themselves; only what they print reaches the model and costs tokens.", "pass"),
    Item("paraphrase", "A job that is still queued or running reserves its maximum budget.",
         "Does a running job count against the budget?", "Yes, its cap is reserved until it finishes.", "pass"),
]


def sdk_ask(model: str = "haiku") -> Callable[[str], str]:
    """An `ask` on the Claude Agent SDK with no tools: one turn, text in, text out."""
    import asyncio

    from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, TextBlock, query

    async def _ask(prompt: str) -> str:
        options = ClaudeAgentOptions(tools=[], max_turns=1, model=model, permission_mode="dontAsk")
        parts = []
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                parts += [b.text for b in message.content if isinstance(b, TextBlock)]
        return "".join(parts)

    return lambda prompt: asyncio.run(_ask(prompt))


if __name__ == "__main__":
    print(json.dumps(calibrate(CALIBRATION, sdk_ask()), indent=2))
