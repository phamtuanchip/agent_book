"""Exercise 9 (Chapter 19): ManagedAgentsRunner against a fake client shaped like the quickstart's calls. Offline."""

import asyncio
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from garage import Catalog, Dispatcher, Ledger  # noqa: E402
from garage.managed_runner import ManagedAgentsRunner, toolset_for  # noqa: E402

AGENTS = Path(__file__).resolve().parents[1] / "garage" / "agents"


class FakeStream:
    def __init__(self, events):
        self.events = events

    def __enter__(self):
        return iter(self.events)

    def __exit__(self, *exc):
        return False


class FakeClient:
    """Records calls; replays a stream like the quickstart's: a tool use, a message, then idle."""

    def __init__(self):
        self.calls = []
        events = [NS(type="agent.tool_use", name="read"),
                  NS(type="agent.message", content=[NS(type="text", text="README says hello.")]),
                  NS(type="session.status_idle"),
                  NS(type="agent.message", content=[NS(type="text", text="after idle: never read")])]
        beta = NS(
            agents=NS(create=lambda **kw: self.calls.append(("agents.create", kw)) or NS(id="agent_1", version=1)),
            environments=NS(create=lambda **kw: self.calls.append(("environments.create", kw)) or NS(id="env_1")),
            sessions=NS(
                create=lambda **kw: self.calls.append(("sessions.create", kw)) or NS(id=f"sesn_{len(self.calls)}"),
                events=NS(stream=lambda sid: FakeStream(events),
                          send=lambda sid, events: self.calls.append(("events.send", events)))))
        self.beta = beta


class ManagedRunnerTest(unittest.TestCase):
    def test_toolset_is_least_privilege(self):
        reader = Catalog.from_folder(AGENTS).get("reader")
        self.assertEqual(toolset_for(reader), {
            "type": "agent_toolset_20260401", "default_config": {"enabled": False},
            "configs": [{"name": "read", "enabled": True}, {"name": "glob", "enabled": True},
                        {"name": "grep", "enabled": True}]})

    def test_runs_through_the_dispatcher_and_reuses_agent_and_environment(self):
        import tempfile
        client, ledger = FakeClient(), Ledger()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = Dispatcher(ledger, Catalog.from_folder(AGENTS), ManagedAgentsRunner(client), tmp.name)
        for prompt in ("first", "second"):
            job = d.submit("acme", "reader", prompt)
            asyncio.run(d.run_job(job))
            self.assertEqual(ledger.status(job.id), "succeeded")
        finished = dict(ledger.events(job.id))["job.finished"]
        self.assertEqual((finished["text"], finished["turns"]), ("README says hello.", 1))
        self.assertIn(("tool.called", {"tool": "read"}), ledger.events(job.id))
        names = [name for name, _ in client.calls]
        self.assertEqual(names.count("agents.create"), 1)          # one agent definition per spec
        self.assertEqual(names.count("environments.create"), 1)
        self.assertEqual(names.count("sessions.create"), 2)        # one session per job
        sent = [kw for name, kw in client.calls if name == "events.send"][-1]
        self.assertEqual(sent, [{"type": "user.message", "content": [{"type": "text", "text": "second"}]}])


if __name__ == "__main__":
    unittest.main()
