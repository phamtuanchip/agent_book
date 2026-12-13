"""Tests for code/watchtower (Chapter 16, Labs 2-4). Offline, stdlib only, synthetic data."""

import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from watchtower import store  # noqa: E402
from watchtower.projector import live_map, project, read_events  # noqa: E402
from watchtower.server import make_server  # noqa: E402
from watchtower.transcripts import read_usage, scan_project  # noqa: E402


def assistant(msg_id, inp, out, cache_read=0, cache_write=0):
    return {"type": "assistant", "message": {"id": msg_id, "usage": {
        "input_tokens": inp, "output_tokens": out,
        "cache_read_input_tokens": cache_read, "cache_creation_input_tokens": cache_write}}}


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(r if isinstance(r, str) else json.dumps(r) for r in rows) + "\n")


class TranscriptTest(unittest.TestCase):
    def test_counts_each_message_once_and_skips_noise(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s1.jsonl"
            write_jsonl(path, [
                {"type": "user", "message": {"content": "hi"}},
                assistant("m1", 10, 5, cache_read=100),
                assistant("m1", 10, 5, cache_read=100),   # same response, second content block
                assistant("m2", 20, 7, cache_write=50),
                "not json",
                {"type": "assistant", "message": {"id": "m3"}},  # no usage
            ])
            usage = read_usage(path)
            self.assertEqual(usage.messages, 2)
            self.assertEqual((usage.input_tokens, usage.output_tokens), (30, 12))
            self.assertEqual(usage.total_input, 30 + 100 + 50)
            self.assertAlmostEqual(usage.cache_hit_rate, 100 / 180)

    def test_subagents_from_nested_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            write_jsonl(project / "s1.jsonl", [assistant("m1", 10, 1)])
            write_jsonl(project / "s1" / "subagents" / "agent-a1.jsonl", [assistant("x1", 5, 2), assistant("x2", 5, 2)])
            [session] = scan_project(project)
            self.assertEqual(session.session_id, "s1")
            self.assertEqual(session.subagents["a1"].messages, 2)
            self.assertEqual(session.total.input_tokens, 20)
            self.assertEqual(session.total.messages, 3)


EVENTS = [
    {"ts": 1, "session_id": "s1", "hook_event_name": "SessionStart", "cwd": "/w"},
    {"ts": 2, "session_id": "s1", "hook_event_name": "UserPromptSubmit"},
    {"ts": 3, "session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Read"},
    {"ts": 4, "session_id": "s1", "hook_event_name": "SubagentStart", "agent_id": "a1", "agent_type": "Explore"},
    {"ts": 5, "session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Grep", "agent_id": "a1",
     "agent_type": "Explore"},
    {"ts": 6, "session_id": "s1", "hook_event_name": "SubagentStop", "agent_id": "a1", "agent_type": "Explore"},
    {"ts": 7, "session_id": "s1", "hook_event_name": "Notification", "notification_type": "permission_prompt"},
]


class ProjectorTest(unittest.TestCase):
    def test_states_and_subagents(self):
        s = project(EVENTS, now=8)["s1"]
        self.assertEqual(s.state, "waiting")
        self.assertEqual((s.tool_calls, s.last_tool), (1, "Read"))   # the subagent's Grep is not the session's
        agent = s.subagents["a1"]
        self.assertEqual((agent.state, agent.agent_type, agent.tool_calls, agent.last_tool), ("done", "Explore", 1, "Grep"))

    def test_stop_idle_end_and_resume(self):
        base = EVENTS[:3]
        self.assertEqual(project(base + [{"ts": 9, "session_id": "s1", "hook_event_name": "Stop"}], now=10)["s1"].state, "idle")
        ended = base + [{"ts": 9, "session_id": "s1", "hook_event_name": "SessionEnd"}]
        self.assertEqual(project(ended, now=10)["s1"].state, "ended")
        resumed = ended + [{"ts": 11, "session_id": "s1", "hook_event_name": "SessionStart"}]
        self.assertEqual(project(resumed, now=12)["s1"].state, "idle")

    def test_stuck_flag(self):
        running = EVENTS[:3]
        self.assertFalse(project(running, now=100, stuck_after=600)["s1"].stuck)
        self.assertTrue(project(running, now=1000, stuck_after=600)["s1"].stuck)

    def test_read_events_tolerates_bad_lines_and_sorts(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "e.jsonl"
            write_jsonl(log, [EVENTS[2], "garbage", {"ts": 1}, EVENTS[0]])
            self.assertEqual([e["ts"] for e in read_events(log)], [1, 3])
            self.assertEqual(read_events(Path(tmp) / "missing.jsonl"), [])


class StoreTest(unittest.TestCase):
    def test_ingest_is_incremental_and_survives_rotation(self):
        with tempfile.TemporaryDirectory() as tmp:
            log, db = Path(tmp) / "e.jsonl", store.connect(Path(tmp) / "e.db")
            write_jsonl(log, EVENTS[:3] + ["garbage"])
            self.assertEqual(store.ingest(db, log), 3)
            self.assertEqual(store.ingest(db, log), 0)                 # nothing new, nothing doubled
            with log.open("a") as fh:
                fh.write(json.dumps(EVENTS[3]) + "\n" + json.dumps(EVENTS[4]))   # last line not finished yet
            self.assertEqual(store.ingest(db, log), 1)
            with log.open("a") as fh:
                fh.write("\n")
            self.assertEqual(store.ingest(db, log), 1)
            write_jsonl(log, [EVENTS[5]])                              # rotated: a new, shorter file
            self.assertEqual(store.ingest(db, log), 1)
            self.assertEqual(len(store.events(db)), 6)

    def test_history_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            log, db = Path(tmp) / "e.jsonl", store.connect(Path(tmp) / "e.db")
            write_jsonl(log, EVENTS)
            store.ingest(db, log)
            [row] = store.history(db)
            self.assertEqual((row["session_id"], row["prompts"], row["tool_calls"], row["subagents"],
                              row["permission_prompts"]), ("s1", 1, 1, 1, 1))
            self.assertEqual(project(store.events(db), now=8)["s1"].state, "waiting")   # same map as from the log


class ServerTest(unittest.TestCase):
    def test_serves_map_and_refuses_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "e.jsonl"
            write_jsonl(log, EVENTS)
            server = make_server(log, Path(tmp) / "projects", port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{server.server_address[1]}"
            try:
                data = json.loads(urllib.request.urlopen(base + "/api/sessions").read())
                self.assertEqual(data[0]["session_id"], "s1")
                self.assertEqual(data, live_map(log))
                self.assertIn(b"Live Map", urllib.request.urlopen(base + "/").read())
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(urllib.request.Request(base + "/api/sessions", data=b"x", method="POST"))
                self.assertEqual(ctx.exception.code, 405)
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
