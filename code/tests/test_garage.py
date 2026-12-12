"""Tests for the minimal platform (Chapter 19). No model calls."""

import asyncio
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from garage import BudgetExceeded, Catalog, CatalogError, Dispatcher, Ledger  # noqa: E402
from garage.catalog import parse_spec  # noqa: E402
from garage.policy import bash_block_reason, make_pre_tool_use_hook  # noqa: E402
from garage.runners import ClaudeSDKRunner, ScriptedRunner  # noqa: E402

AGENTS = Path(__file__).resolve().parents[1] / "garage" / "agents"


class CatalogTest(unittest.TestCase):
    def test_loads_shipped_agents(self):
        catalog = Catalog.from_folder(AGENTS)
        self.assertEqual(catalog.names(), ["fixer", "reader"])
        self.assertEqual(catalog.get("reader").tools, ("Read", "Glob", "Grep"))

    def test_rejects_unknown_tool(self):
        with self.assertRaises(CatalogError):
            parse_spec({"name": "x1", "description": "d", "prompt": "p", "tools": ["Teleport"]})

    def test_rejects_huge_budget(self):
        with self.assertRaises(CatalogError):
            parse_spec({"name": "x1", "description": "d", "prompt": "p", "max_budget_usd": 999})


class PolicyTest(unittest.TestCase):
    def test_reasons(self):
        self.assertEqual(bash_block_reason("rm -rf build"), "recursive force delete")
        self.assertEqual(bash_block_reason("env"), "dumping environment variables")
        self.assertIsNone(bash_block_reason("pytest -q"))

    def test_hook_denies_in_sdk_shape(self):
        seen = []
        hook = make_pre_tool_use_hook(lambda kind, data: seen.append(kind))
        out = asyncio.run(hook({"hook_event_name": "PreToolUse", "tool_name": "Bash",
                                "tool_input": {"command": "git push -f origin x"}}, None, None))
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual(seen, ["tool.blocked"])
        ok = asyncio.run(hook({"tool_name": "Read", "tool_input": {}}, None, None))
        self.assertEqual(ok, {})


class DispatcherTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = Ledger()
        self.catalog = Catalog.from_folder(AGENTS)

    def tearDown(self):
        self.tmp.cleanup()

    def dispatcher(self, runner, **kw):
        return Dispatcher(self.ledger, self.catalog, runner, self.tmp.name, **kw)

    def test_job_runs_and_is_recorded(self):
        runner = ScriptedRunner([
            {"tool_name": "Read", "tool_input": {"file_path": "a.py"}},
            {"tool_name": "Bash", "tool_input": {"command": "rm -rf /"}},  # reader has no Bash
        ], answer="all good", cost_usd=0.2)
        d = self.dispatcher(runner)
        job = d.submit("acme", "reader", "look around")
        asyncio.run(d.run_job(job))
        kinds = [k for k, _ in self.ledger.events(job.id)]
        self.assertEqual(kinds, ["job.queued", "job.started", "tool.called", "tool.blocked", "job.finished"])
        self.assertEqual(self.ledger.status(job.id), "succeeded")
        self.assertAlmostEqual(self.ledger.spent("acme"), 0.2)
        self.assertTrue((Path(self.tmp.name) / "acme" / job.id).is_dir())

    def test_policy_blocks_even_when_tool_is_allowed(self):
        runner = ScriptedRunner([{"tool_name": "Bash", "tool_input": {"command": "git push origin main"}}])
        d = self.dispatcher(runner)
        job = d.submit("acme", "fixer", "fix it")
        asyncio.run(d.run_job(job))
        blocked = [data for kind, data in self.ledger.events(job.id) if kind == "tool.blocked"]
        self.assertEqual(blocked[0]["reason"], "push to the main branch")

    def test_budget_refuses_new_trips(self):
        d = self.dispatcher(ScriptedRunner(cost_usd=0.5), tenant_budget_usd=1.0)
        first = d.submit("acme", "reader", "1")
        asyncio.run(d.run_job(first))
        d.submit("acme", "reader", "2")  # 0.5 spent + 0.5 worst case = 1.0, still allowed
        with self.assertRaises(BudgetExceeded):
            d.submit("acme", "fixer", "3")  # worst case 3.0 would exceed it

    def test_crashing_runner_marks_job_failed(self):
        d = self.dispatcher(ScriptedRunner(fail="sandbox died"))
        job = d.submit("acme", "reader", "x")
        asyncio.run(d.run_job(job))
        self.assertEqual(self.ledger.status(job.id), "failed")
        self.assertIn("sandbox died", self.ledger.events(job.id)[-1][1]["error"])

    def test_concurrency_is_bounded(self):
        runner = ScriptedRunner([{"tool_name": "Read", "tool_input": {}}] * 3)
        d = self.dispatcher(runner, max_concurrency=2)
        jobs = [d.submit("acme", "reader", str(i)) for i in range(6)]
        asyncio.run(d.run_all(jobs))
        self.assertEqual(runner.peak, 2)
        self.assertTrue(all(self.ledger.status(j.id) == "succeeded" for j in jobs))


try:
    import claude_agent_sdk  # noqa: F401
except ImportError:
    claude_agent_sdk = None


@unittest.skipIf(claude_agent_sdk is None, "claude-agent-sdk not installed")
class SDKRunnerOptionsTest(unittest.TestCase):
    def test_options_are_locked_down(self):
        spec = Catalog.from_folder(AGENTS).get("reader")
        options = ClaudeSDKRunner().build_options(spec, "/tmp/work", lambda k, d: None)
        self.assertEqual(options.tools, ["Read", "Glob", "Grep"])
        self.assertEqual(options.permission_mode, "dontAsk")
        self.assertEqual(options.setting_sources, [])
        self.assertEqual(options.max_budget_usd, 0.5)
        self.assertEqual(str(options.cwd), "/tmp/work")
        self.assertIn("PreToolUse", options.hooks)


if __name__ == "__main__":
    unittest.main()
