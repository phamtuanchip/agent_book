"""Tests for code/admin (Chapter 15). Offline, stdlib only."""

import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from admin.actions import ActionError, Actions  # noqa: E402
from admin.audit import Audit  # noqa: E402
from admin.guard import Denied, Guard, sign_hs256, verify_hs256  # noqa: E402
from admin.server import make_server  # noqa: E402

SECRET, ORIGIN = b"test-secret", "https://admin.example.com"


def token(email="owner@example.com", exp=4_000_000_000, aud="admin", secret=SECRET):
    return sign_hs256({"email": email, "exp": exp, "aud": aud}, secret)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.kill = Path(self.tmp.name) / "kill"
        self.guard = Guard(SECRET, "admin", frozenset({"owner@example.com"}), ORIGIN, self.kill)

    def tearDown(self):
        self.tmp.cleanup()

    def status(self, headers):
        try:
            self.guard.identity(headers)
            return 200
        except Denied as d:
            return d.status

    def test_identity_checks(self):
        self.assertEqual(self.guard.identity({"authorization": "Bearer " + token()}), "owner@example.com")
        self.assertEqual(self.status({}), 401)
        self.assertEqual(self.status({"authorization": "Bearer " + token(secret=b"other")}), 401)
        self.assertEqual(self.status({"authorization": "Bearer " + token(exp=1)}), 401)
        self.assertEqual(self.status({"authorization": "Bearer " + token(aud="dashboard")}), 401)
        self.assertEqual(self.status({"authorization": "Bearer " + token(email="guest@example.com")}), 403)
        self.assertEqual(self.status({"authorization": "Bearer not.a.token"}), 401)

    def test_alg_none_is_refused(self):
        header, body, _ = token().split(".")
        forged = "eyJhbGciOiJub25lIn0." + body + "."
        with self.assertRaises(Denied):
            verify_hs256(forged, SECRET, "admin")

    def test_kill_switch(self):
        self.kill.touch()
        self.assertEqual(self.status({"authorization": "Bearer " + token()}), 503)

    def test_write_needs_origin_and_csrf(self):
        csrf = self.guard.csrf_token("owner@example.com")
        self.guard.check_write({"origin": ORIGIN}, "owner@example.com", csrf)
        with self.assertRaises(Denied):
            self.guard.check_write({"origin": "https://evil.example"}, "owner@example.com", csrf)
        with self.assertRaises(Denied):
            self.guard.check_write({"origin": ORIGIN}, "owner@example.com", "")


class ActionsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.logs = Path(self.tmp.name) / "logs"
        self.logs.mkdir()
        (self.logs / "app.log").write_text("\n".join(f"line {i}" for i in range(300)))
        (Path(self.tmp.name) / "secret.txt").write_text("do not read")
        self.actions = Actions(self.logs, frozenset({"my-dashboard"}), alerts={"disk-low": ("disk_usage", {})})

    def tearDown(self):
        self.tmp.cleanup()

    def test_tail_log_reads_last_lines_only_inside_folder(self):
        out = self.actions.run("tail_log", {"name": "app.log"})
        self.assertEqual(len(out.splitlines()), 200)
        self.assertTrue(out.endswith("line 299"))
        for bad in ("../secret.txt", "/etc/passwd", ".hidden", "missing.log"):
            with self.assertRaises(ActionError):
                self.actions.run("tail_log", {"name": bad})

    def test_restart_only_allowlisted_and_dry_run(self):
        self.assertEqual(self.actions.run("restart", {"service": "my-dashboard"}),
                         "dry run: systemctl restart my-dashboard")
        with self.assertRaises(ActionError):
            self.actions.run("restart", {"service": "sshd; rm -rf /"})

    def test_unknown_action_and_extra_args(self):
        with self.assertRaises(ActionError):
            self.actions.run("shell", {"cmd": "id"})
        with self.assertRaises(ActionError):
            self.actions.run("disk_usage", {"path": "/"})

    def test_alert_maps_to_action_not_command(self):
        self.assertEqual(self.actions.for_alert("disk-low"), ("disk_usage", {}))
        with self.assertRaises(ActionError):
            self.actions.for_alert("rm -rf /")


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "logs").mkdir()
        (root / "logs" / "app.log").write_text("ok\n")
        self.kill = root / "kill"
        self.guard = Guard(SECRET, "admin", frozenset({"owner@example.com"}), ORIGIN, self.kill)
        self.audit = Audit(root / "audit.jsonl")
        self.server = make_server(self.guard, Actions(root / "logs", frozenset()), self.audit, port=0)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def call(self, path, body=None, origin=ORIGIN, auth=True):
        headers = {"Origin": origin, "Content-Type": "application/json"}
        if auth:
            headers["Authorization"] = "Bearer " + token()
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(self.base + path, data=data, headers=headers)
        try:
            with urllib.request.urlopen(request) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def test_end_to_end_with_audit(self):
        self.assertEqual(self.call("/", auth=False)[0], 401)
        status, page = self.call("/")
        self.assertEqual(status, 200)
        csrf = self.guard.csrf_token("owner@example.com")
        self.assertIn(csrf.encode(), page)
        status, body = self.call("/api/run", {"action": "tail_log", "args": {"name": "app.log"}, "csrf": csrf})
        self.assertEqual((status, json.loads(body)["output"]), (200, "ok"))
        self.assertEqual(self.call("/api/run", {"action": "tail_log", "args": {"name": "app.log"}, "csrf": csrf},
                                   origin="https://evil.example")[0], 403)
        self.assertEqual(self.call("/api/run", {"action": "shell", "args": {}, "csrf": csrf})[0], 400)
        self.kill.touch()
        self.assertEqual(self.call("/api/run", {"action": "disk_usage", "args": {}, "csrf": csrf})[0], 503)
        outcomes = [r["outcome"] for r in self.audit.read()]
        self.assertEqual(outcomes, ["attempt", "ok", "denied", "attempt", "refused", "denied"])
        self.assertNotIn("output", json.dumps(self.audit.read()))   # the audit never stores output


if __name__ == "__main__":
    unittest.main()
