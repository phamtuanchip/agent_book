"""Exercises 7 (agent tree), 8 (eval lane) and 10 (tenant policy), offline."""

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from garage.catalog import Catalog  # noqa: E402
from garage.contracts import RunResult, TenantPolicy  # noqa: E402
from garage.dispatcher import BudgetExceeded, Dispatcher, PolicyRefused  # noqa: E402
from garage.eval_lane import gate, run_lane  # noqa: E402
from garage.ledger import Ledger  # noqa: E402
from garage.policy import agent_tree, make_subagent_hooks  # noqa: E402

AGENTS = Path(__file__).resolve().parents[1] / "garage" / "agents"


class RecordingRunner:
    def __init__(self):
        self.specs = []

    async def run(self, spec, prompt, workdir, emit):
        self.specs.append(spec)
        return RunResult(ok=True, text="ok", cost_usd=0.01)


class TenantPolicyTest(unittest.TestCase):
    def make(self, policies):
        self.runner = RecordingRunner()
        self.ledger = Ledger()
        return Dispatcher(self.ledger, Catalog.from_folder(AGENTS), self.runner, "/tmp/unused-garage",
                          policies=policies)

    def test_denied_tool_is_removed_before_the_run(self):
        d = self.make({"acme": TenantPolicy(denied_tools=frozenset({"Bash"}))})
        job = d.submit("acme", "fixer", "fix")
        asyncio.run(d.run_job(job))
        self.assertNotIn("Bash", self.runner.specs[0].tools)
        self.assertIn("Edit", self.runner.specs[0].tools)
        kinds = dict(self.ledger.events(job.id))
        self.assertEqual(kinds["policy.applied"]["removed_tools"], ["Bash"])

    def test_other_tenants_unaffected(self):
        d = self.make({"acme": TenantPolicy(denied_tools=frozenset({"Bash"}))})
        asyncio.run(d.run_job(d.submit("other", "fixer", "fix")))
        self.assertIn("Bash", self.runner.specs[0].tools)

    def test_agent_not_in_contract_is_refused(self):
        d = self.make({"acme": TenantPolicy(allowed_agents=frozenset({"reader"}))})
        with self.assertRaises(PolicyRefused):
            d.submit("acme", "fixer", "fix")
        self.assertEqual(self.ledger.jobs(), [])

    def test_lower_budget_cap_counts_in_reservation(self):
        d = self.make({"acme": TenantPolicy(max_budget_usd=1.0)})
        d.tenant_budget_usd = 2.5
        d.submit("acme", "fixer", "a")       # reserves 1.0, not the fixer's own 3.0
        d.submit("acme", "fixer", "b")       # 2.0
        with self.assertRaises(BudgetExceeded):
            d.submit("acme", "fixer", "c")   # 3.0 > 2.5

    def test_policy_never_widens(self):
        d = self.make({"acme": TenantPolicy(max_budget_usd=99.0)})
        self.assertEqual(d.effective_spec("acme", "reader").max_budget_usd, 0.5)


class AgentTreeTest(unittest.TestCase):
    def test_hooks_record_ids_only_and_tree_rebuilds(self):
        events = []
        start, stop = make_subagent_hooks(lambda k, d: events.append((k, d)))
        asyncio.run(start({"agent_id": "a1", "agent_type": "Explore"}, None, None))
        asyncio.run(start({"agent_id": "a2", "agent_type": "general-purpose"}, None, None))
        asyncio.run(stop({"agent_id": "a1", "agent_type": "Explore",
                          "last_assistant_message": "secret tenant data"}, None, None))
        self.assertNotIn("secret", str(events))
        tree = {row["agent_id"]: row for row in agent_tree(events)}
        self.assertTrue(tree["a1"]["finished"])
        self.assertFalse(tree["a2"]["finished"])   # still running, or lost: worth an alert


class EvalLaneTest(unittest.TestCase):
    class Answers:
        def __init__(self, text):
            self.text, self.seen = text, []

        async def run(self, spec, prompt, workdir, emit):
            self.seen.append(sorted(p.name for p in Path(workdir).iterdir()))
            return RunResult(ok=True, text=self.text, cost_usd=0.002)

    def test_fixture_copied_and_gate(self):
        good = self.Answers("Port 8080. PostgreSQL 16. CHANGELOG.md is not there.")
        report = run_lane(Catalog.from_folder(AGENTS), good)
        self.assertEqual(report["reader"]["pass_rate"], 1.0)
        self.assertEqual(good.seen[0], ["README.md"])     # a fresh copy of the fixture folder
        self.assertEqual(gate(report, 0.8), [])
        bad = run_lane(Catalog.from_folder(AGENTS), self.Answers("port 8000"))
        self.assertEqual(gate(bad, 0.8), ["reader"])


if __name__ == "__main__":
    unittest.main()
