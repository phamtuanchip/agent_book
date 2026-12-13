"""Chapter 13 nightly job and chapter 10 cost report, offline (fake runner, fake HTTP)."""

import asyncio
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from garage.ledger import Ledger  # noqa: E402
from nightly.nightly import Lock, run_nightly  # noqa: E402
from test_garage_exercises import WritingRunner, make_remote  # noqa: E402

from garage.runners import RunResult  # noqa: E402


class CostlyWriter(WritingRunner):
    async def run(self, spec, prompt, workdir, emit):
        result = await super().run(spec, prompt, workdir, emit)
        return RunResult(ok=True, text="Changed FIX.md.", cost_usd=0.07, turns=4)


class FakeHTTP:
    def __init__(self):
        self.calls = []

    def __call__(self, url, body, headers):
        self.calls.append((url, body, headers))
        return {"html_url": "https://github.com/example/repo/pull/7"} if "/pulls" in url else {}


class NightlyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.remote = make_remote(self.root)
        self.db = str(self.root / "n.sqlite3")

    def tearDown(self):
        self.tmp.cleanup()

    def night(self, http, budget=5.0, env=None):
        env = {"NIGHTLY_WEBHOOK_URL": "https://hooks.example/x", "GITHUB_TOKEN": "t"} if env is None else env
        return asyncio.run(run_nightly(str(self.remote), "fix it", budget, self.db, str(self.root / "w"),
                                       runner=CostlyWriter(), github="example/repo", post=http, env=env))

    def test_branch_draft_pr_and_one_notification(self):
        http = FakeHTTP()
        text = self.night(http)
        pr = [c for c in http.calls if c[0].endswith("/pulls")]
        hooks = [c for c in http.calls if c[0].startswith("https://hooks.example")]
        self.assertEqual(len(pr), 1)
        self.assertTrue(pr[0][1]["draft"])
        self.assertTrue(pr[0][1]["head"].startswith("garage/"))
        self.assertEqual(len(hooks), 1)
        self.assertIn("REVIEW", text)
        self.assertIn("pull/7", hooks[0][1]["text"])
        self.assertIn("$0.0700", text)

    def test_no_token_means_no_pr(self):
        http = FakeHTTP()
        text = self.night(http, env={})
        self.assertEqual(http.calls, [])          # no webhook either: printed
        self.assertIn("no PR opened", text)

    def test_budget_exhausted_skips_without_running(self):
        http = FakeHTTP()
        self.night(http, budget=3.5)              # fixer cap 3.0 fits, spends 0.07
        text = self.night(http, budget=3.05)      # 0.07 spent + 3.0 cap > 3.05
        self.assertIn("SKIPPED", text)
        self.assertEqual(len(Ledger(self.db).jobs()), 1)

    def test_lock_refuses_overlap(self):
        path = self.root / "n.lock"
        with Lock(path):
            with self.assertRaises(RuntimeError):
                with Lock(path):
                    pass
        self.assertFalse(path.exists())


class CostReportTest(unittest.TestCase):
    def test_per_day_and_agent(self):
        ledger = Ledger()
        for agent, cost, status in [("fixer", 0.07, "succeeded"), ("fixer", 0.05, "failed"),
                                    ("reader", 0.01, "succeeded")]:
            job = ledger.create_job("t", agent, "p")
            ledger.record_cost(job.id, "t", cost)
            ledger.set_status(job.id, status)
        ledger.create_job("t", "fixer", "still queued")   # not counted
        rows = {r["agent"]: r for r in ledger.cost_report()}
        self.assertEqual(rows["fixer"]["jobs"], 2)
        self.assertEqual(rows["fixer"]["failed"], 1)
        self.assertAlmostEqual(rows["fixer"]["cost_usd"], 0.12)
        self.assertAlmostEqual(rows["fixer"]["mean_cost_usd"], 0.06)
        self.assertEqual(rows["reader"]["day"], time.strftime("%Y-%m-%d", time.gmtime()))


if __name__ == "__main__":
    unittest.main()


class HeartbeatTest(unittest.TestCase):
    def test_missing_stale_stuck_and_ok(self):
        from nightly.heartbeat import check
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "n.sqlite3")
            self.assertIn("no nightly run", check(db, 26))
            ledger = Ledger(db)
            job = ledger.create_job("nightly", "fixer", "fix")
            ledger.set_status(job.id, "needs_approval")
            now = time.time()
            self.assertIsNone(check(db, 26, now=now + 3600))
            self.assertIn("27 h ago", check(db, 26, now=now + 27 * 3600))
            stuck = ledger.create_job("nightly", "fixer", "fix again")
            ledger.set_status(stuck.id, "running")
            self.assertIn("still running", check(db, 26, now=time.time() + 3 * 3600))
