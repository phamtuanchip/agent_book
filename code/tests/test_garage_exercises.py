"""Chapter 19 exercises 1, 2, 3 and 6: git workspace, timeout, HTTP gateway, four-eyes approval. Offline."""

import asyncio
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from admin.guard import sign_hs256  # noqa: E402
from garage import Catalog, Dispatcher, Ledger  # noqa: E402
from garage.contracts import RunResult  # noqa: E402
from garage.gateway import Gateway, make_server  # noqa: E402
from garage.workspace import GitWorkspace  # noqa: E402

AGENTS = Path(__file__).resolve().parents[1] / "garage" / "agents"
SECRET = b"gateway-test"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True, env=ENV).stdout.strip()


def make_remote(root: Path) -> Path:
    """A bare 'tenant repository' with one commit on main."""
    remote, seed = root / "remote.git", root / "seed"
    sh(root, "git", "init", "-q", "--bare", "-b", "main", str(remote))
    sh(root, "git", "clone", "-q", str(remote), str(seed))
    (seed / "README.md").write_text("hello\n")
    sh(seed, "git", "add", ".")
    sh(seed, "git", "commit", "-q", "-m", "init")
    sh(seed, "git", "push", "-q", "origin", "HEAD:main")
    return remote


class WritingRunner:
    """Pretends to be an agent that edits a file in its workdir."""

    async def run(self, spec, prompt, workdir, emit):
        (Path(workdir) / "FIX.md").write_text(f"fixed: {prompt}\n")
        (Path(workdir) / "__pycache__").mkdir()
        (Path(workdir) / "__pycache__" / "x.cpython-313.pyc").write_bytes(b"junk")
        (Path(workdir) / ".env").write_text("TOKEN=secret\n")
        emit("tool.called", {"tool": "Write"})
        return RunResult(ok=True, text="Added FIX.md", cost_usd=0.02, turns=2)


class SlowRunner:
    async def run(self, spec, prompt, workdir, emit):
        await asyncio.sleep(5)
        return RunResult(ok=True)


class WorkspaceAndTimeoutTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.remote = make_remote(self.root)
        self.catalog = Catalog.from_folder(AGENTS)

    def tearDown(self):
        self.tmp.cleanup()

    def test_changes_land_on_a_pushed_branch_not_on_main(self):
        ledger = Ledger()
        d = Dispatcher(ledger, self.catalog, WritingRunner(), self.root / "work", workspace=GitWorkspace(str(self.remote)))
        job = d.submit("acme", "fixer", "typo")
        asyncio.run(d.run_job(job))
        self.assertEqual(ledger.status(job.id), "needs_approval")
        kinds = [k for k, _ in ledger.events(job.id)]
        self.assertIn("workspace.prepared", kinds)
        self.assertIn("approval.requested", kinds)
        branches = sh(self.root, "git", "--git-dir", str(self.remote), "branch", "--format=%(refname:short)")
        self.assertIn(f"garage/{job.id}", branches.splitlines())
        main_files = sh(self.root, "git", "--git-dir", str(self.remote), "ls-tree", "--name-only", "main")
        self.assertNotIn("FIX.md", main_files)               # nothing reaches main without a person
        branch_files = sh(self.root, "git", "--git-dir", str(self.remote), "ls-tree", "-r", "--name-only",
                          f"garage/{job.id}").splitlines()
        self.assertEqual(sorted(branch_files), ["FIX.md", "README.md"])   # no __pycache__, no .env

    def test_no_changes_means_no_branch(self):
        ledger = Ledger()

        class ReadOnly:
            async def run(self, spec, prompt, workdir, emit):
                return RunResult(ok=True, text="nothing to do")

        d = Dispatcher(ledger, self.catalog, ReadOnly(), self.root / "work", workspace=GitWorkspace(str(self.remote)))
        job = d.submit("acme", "reader", "look")
        asyncio.run(d.run_job(job))
        self.assertEqual(ledger.status(job.id), "succeeded")
        self.assertEqual(dict(ledger.events(job.id))["workspace.saved"], {"pushed": False, "reason": "no changes"})

    def test_budget_reserves_jobs_in_flight(self):
        d = Dispatcher(Ledger(), self.catalog, SlowRunner(), self.root / "work", tenant_budget_usd=5.0)
        d.submit("acme", "fixer", "one")                          # reserves 3.0
        from garage import BudgetExceeded
        with self.assertRaises(BudgetExceeded):
            d.submit("acme", "fixer", "two")                      # 3.0 + 3.0 > 5.0 although nothing is spent yet
        d.submit("globex", "fixer", "other tenant")              # budgets are per tenant

    def test_wall_clock_timeout(self):
        ledger = Ledger()
        d = Dispatcher(ledger, self.catalog, SlowRunner(), self.root / "work", job_timeout_s=0.1)
        job = d.submit("acme", "reader", "slow")
        started = time.monotonic()
        asyncio.run(d.run_job(job))
        self.assertLess(time.monotonic() - started, 2)
        self.assertEqual(ledger.status(job.id), "timed_out")
        self.assertEqual(ledger.events(job.id)[-1], ("job.timeout", {"after_s": 0.1}))


class GatewayTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.remote = make_remote(root)
        self.ledger = Ledger()
        dispatcher = Dispatcher(self.ledger, Catalog.from_folder(AGENTS), WritingRunner(), root / "work",
                                tenant_budget_usd=7.0, workspace=GitWorkspace(str(self.remote)))
        self.gateway = Gateway(dispatcher, self.ledger, SECRET)
        self.server = make_server(self.gateway, port=0)
        import threading
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.gateway.close()
        self.tmp.cleanup()

    def call(self, method, path, who=None, body=None):
        headers = {"Content-Type": "application/json"}
        if who:
            sub, tenant, role = who
            headers["Authorization"] = "Bearer " + sign_hs256(
                {"sub": sub, "tenant": tenant, "role": role, "aud": "garage", "exp": 4_000_000_000}, SECRET)
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def wait(self, job_id, who):
        for _ in range(100):
            status, job = self.call("GET", f"/jobs/{job_id}", who)
            if job.get("status") not in ("queued", "running"):
                return job
            time.sleep(0.05)
        self.fail("job did not finish")

    def test_submit_isolate_approve_merge(self):
        dev, lead, other = ("dev", "acme", "member"), ("lead", "acme", "approver"), ("eve", "globex", "approver")
        self.assertEqual(self.call("POST", "/jobs", None, {"agent": "fixer", "prompt": "x"})[0], 401)
        self.assertEqual(self.call("POST", "/jobs", dev, {"agent": "nope", "prompt": "x"})[0], 400)
        status, body = self.call("POST", "/jobs", dev, {"agent": "fixer", "prompt": "typo"})
        self.assertEqual(status, 202)
        job_id = body["id"]
        self.assertEqual(self.wait(job_id, dev)["status"], "needs_approval")

        self.assertEqual(self.call("GET", f"/jobs/{job_id}", other)[0], 404)           # other tenant: invisible
        self.assertEqual(self.call("POST", f"/jobs/{job_id}/approve", other)[0], 404)
        self.assertEqual(self.call("POST", f"/jobs/{job_id}/approve", dev)[0], 403)     # not an approver
        self.assertEqual(self.call("POST", f"/jobs/{job_id}/approve", ("dev", "acme", "approver"))[0], 403)  # four eyes
        status, body = self.call("POST", f"/jobs/{job_id}/approve", lead)
        self.assertEqual((status, body["status"]), (200, "merged"))
        self.assertEqual(self.call("POST", f"/jobs/{job_id}/approve", lead)[0], 409)    # only once

        main_files = sh(Path(self.tmp.name), "git", "--git-dir", str(self.remote), "ls-tree", "--name-only", "main")
        self.assertIn("FIX.md", main_files)
        kinds = [e["kind"] for e in self.call("GET", f"/jobs/{job_id}/events", dev)[1]]
        self.assertEqual(kinds[-4:], ["approval.requested", "job.finished", "approval.granted", "job.merged"])

    def test_budget_refused_with_402(self):
        self.gateway.dispatcher.tenant_budget_usd = 2.0          # fixer's cap is 3.0
        self.assertEqual(self.call("POST", "/jobs", ("dev", "acme", "member"), {"agent": "fixer", "prompt": "x"})[0], 402)

if __name__ == "__main__":
    unittest.main()


class ApprovalPolicyTest(GatewayTest):
    """Chapter 14: two approvers for a risky agent, and approvals that expire."""

    def submit_and_wait(self, dev):
        job_id = self.call("POST", "/jobs", dev, {"agent": "fixer", "prompt": "typo"})[1]["id"]
        self.assertEqual(self.wait(job_id, dev)["status"], "needs_approval")
        return job_id

    def test_two_approvers_needed(self):
        self.gateway.required_approvals = {"fixer": 2}
        dev, lead, sec = ("dev", "acme", "member"), ("lead", "acme", "approver"), ("sec", "acme", "approver")
        job_id = self.submit_and_wait(dev)
        status, body = self.call("POST", f"/jobs/{job_id}/approve", lead)
        self.assertEqual((status, body["status"], body["approvals"], body["required"]), (200, "needs_approval", 1, 2))
        self.assertEqual(self.call("POST", f"/jobs/{job_id}/approve", lead)[0], 409)   # same person twice
        status, body = self.call("POST", f"/jobs/{job_id}/approve", sec)
        self.assertEqual(body["status"], "merged")

    def test_expired_request_is_not_merged(self):
        dev, lead = ("dev", "acme", "member"), ("lead", "acme", "approver")
        job_id = self.submit_and_wait(dev)
        self.gateway.clock = lambda: time.time() + 73 * 3600
        self.assertEqual(self.call("POST", f"/jobs/{job_id}/approve", lead)[0], 410)
        self.assertEqual(self.wait(job_id, dev)["status"], "expired")
        main_files = sh(Path(self.tmp.name), "git", "--git-dir", str(self.remote), "ls-tree", "--name-only", "main")
        self.assertNotIn("FIX.md", main_files)
