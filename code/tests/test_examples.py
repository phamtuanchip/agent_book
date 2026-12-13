"""Tests for code/examples. No network: the Anthropic client is faked."""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

try:
    import manual_loop
except ImportError:  # anthropic not installed
    manual_loop = None


def block(**kw):
    return SimpleNamespace(**kw)


class FakeMessages:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        return self.responses.pop(0)


class FakeClient:
    def __init__(self, responses):
        self.beta = SimpleNamespace(messages=FakeMessages(responses))


@unittest.skipIf(manual_loop is None, "anthropic SDK not installed")
class ManualLoopTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "chapters").mkdir()
        (self.root / "chapters" / "01.md").write_text("x")

    def tearDown(self):
        self.tmp.cleanup()

    def test_tool_then_answer(self):
        client = FakeClient([
            block(stop_reason="tool_use", content=[
                block(type="tool_use", id="t1", name="list_files", input={"folder": "chapters"})]),
            block(stop_reason="end_turn", content=[block(type="text", text="One file: 01.md")]),
        ])
        answer = manual_loop.run_agent(client, "which files?", self.root)
        self.assertEqual(answer, "One file: 01.md")
        second_call = client.beta.messages.calls[1]
        tool_result = second_call["messages"][-1]["content"][0]
        self.assertEqual(tool_result["tool_use_id"], "t1")
        self.assertIn("chapters/01.md", tool_result["content"])
        self.assertFalse(tool_result["is_error"])

    def test_fence_refuses_parent_folder(self):
        text, is_error = manual_loop.list_files(self.root, "..")
        self.assertTrue(is_error)
        self.assertIn("outside", text)

    def test_turn_limit(self):
        looping = block(stop_reason="tool_use", content=[
            block(type="tool_use", id="t", name="list_files", input={"folder": "chapters"})])
        client = FakeClient([looping] * 3)
        self.assertIn("reached 3 turns", manual_loop.run_agent(client, "x", self.root, max_turns=3))

    def test_refusal(self):
        client = FakeClient([block(stop_reason="refusal", content=[])])
        self.assertIn("declined", manual_loop.run_agent(client, "x", self.root))


if __name__ == "__main__":
    unittest.main()


import mini_eval  # noqa: E402  (stdlib only)


class MiniEvalTest(unittest.TestCase):
    cases = [
        mini_eval.Case("files", "Which chapters exist?", ["01-the-agent-loop.md"], ["99-"]),
        mini_eval.Case("hooks", "Which hook can block a tool?", ["PreToolUse"], []),
    ]

    def test_pass_rate_and_cost(self):
        answers = {"Which chapters exist?": "01-the-agent-loop.md and 02-harnesses.md",
                   "Which hook can block a tool?": "PostToolUse"}  # wrong on purpose
        report = mini_eval.run_eval(self.cases, lambda t: (answers[t], 0.02), trials=2)
        self.assertEqual(report["pass_rate"], 0.5)
        self.assertAlmostEqual(report["cost_per_case_usd"], 0.02)

    def test_crash_is_a_failed_case(self):
        def broken(task):
            raise RuntimeError("rate limited")
        report = mini_eval.run_eval(self.cases[:1], broken)
        self.assertEqual(report["pass_rate"], 0.0)
        self.assertIn("rate limited", report["rows"][0]["answer"])

    def test_forbidden_text_fails(self):
        self.assertFalse(mini_eval.grade(self.cases[0], "01-the-agent-loop.md, 99-made-up.md"))


class ToolRunnerExampleTest(unittest.TestCase):
    """Chapter 1: the Tool Runner version. Offline: the tool's schema and fence, not the model call."""

    def setUp(self):
        try:
            import tool_runner_loop
        except ImportError:
            self.skipTest("needs the anthropic package")
        self.mod = tool_runner_loop

    def test_schema_from_docstring(self):
        spec = self.mod.list_files.to_dict()
        self.assertEqual(spec["name"], "list_files")
        self.assertEqual(spec["input_schema"]["required"], ["folder"])
        self.assertIn("relative to the project root", spec["input_schema"]["properties"]["folder"]["description"])

    def test_fence(self):
        from anthropic.lib.tools import ToolError
        with self.assertRaises(ToolError):
            self.mod.list_files.call({"folder": "../.."})
