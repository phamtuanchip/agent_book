"""Exercise 5 (Chapter 19): the SQLite SessionStore passes the Agent SDK's own conformance suite."""

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    from claude_agent_sdk.testing import run_session_store_conformance
    from garage.session_store import SQLiteSessionStore
except ImportError:  # SDK not installed: the rest of the suite stays dependency-free
    run_session_store_conformance = None


@unittest.skipIf(run_session_store_conformance is None, "pip install claude-agent-sdk to run this test")
class SessionStoreConformanceTest(unittest.TestCase):
    def test_sdk_conformance_suite(self):
        asyncio.run(run_session_store_conformance(SQLiteSessionStore))   # a fresh in-memory database per contract

    def test_survives_a_new_connection(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "sessions.db")
            key = {"project_key": "p", "session_id": "s"}
            asyncio.run(SQLiteSessionStore(path).append(key, [{"type": "user", "n": 1}]))
            self.assertEqual(asyncio.run(SQLiteSessionStore(path).load(key)), [{"type": "user", "n": 1}])


if __name__ == "__main__":
    unittest.main()
