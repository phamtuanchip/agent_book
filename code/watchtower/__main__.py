"""python -m watchtower usage | map | serve   (run from the code/ folder)

usage   token usage per session and subagent, from Claude Code transcripts   (Lab 2)
map     the Live Map in the terminal, from the observer hook's log             (Lab 3)
serve   the Live Map as a read-only web page on http://127.0.0.1:8765         (Labs 3-4)
history copy the log into SQLite and list past sessions                        (Lab 4)
alerts  check the rules once and notify new alerts (run it from a timer)         (Lab 5)
tree    the agent tree from an OpenTelemetry Collector file export                (Lab 8)
"""

from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

from . import store
from .alerts import Notifier, Rules, evaluate
from .tree import from_file, render
from .projector import live_map
from .server import make_server
from .transcripts import scan_all

DEFAULT_LOG = Path(os.environ.get("AGENT_EVENTS_LOG", Path.home() / ".agent-events.jsonl"))
DEFAULT_PROJECTS = Path.home() / ".claude" / "projects"
DEFAULT_DB = Path.home() / ".agent-events.db"
DEFAULT_ALERT_STATE = Path.home() / ".agent-alerts.json"


def show_usage(root: Path) -> None:
    if not root.is_dir():
        print(f"no transcripts under {root}")
        return
    for project, sessions in scan_all(root).items():
        print(project)
        for s in sessions:
            t = s.total
            print(f"  {s.session_id[:8]}  msgs {t.messages:4}  read {t.total_input:>10,}  "
                  f"(cache hit {t.cache_hit_rate:4.0%})  wrote {t.output_tokens:>8,}  subagents {len(s.subagents)}")
            for agent_id, u in s.subagents.items():
                print(f"      └ {agent_id[:10]:10}  msgs {u.messages:4}  read {u.total_input:>10,}  wrote {u.output_tokens:>8,}")


def show_map(log: Path) -> None:
    sessions = live_map(log)
    if not sessions:
        print(f"no events in {log}: register code/hooks/observe.py (see code/hooks/settings.example.json)")
    for s in sessions:
        flag = "STUCK? " if s["stuck"] else ""
        when = time.strftime("%H:%M:%S", time.localtime(s["last_seen"]))
        print(f"{flag}{s['state']:8} {s['session_id'][:8]}  last {when}  tools {s['tool_calls']}  {s['cwd']}")
        for a in s["subagents"]:
            print(f"    └ {a['state']:7} {a['agent_type'] or 'agent'}  {a['agent_id'][:10]}  tools {a['tool_calls']}")


def show_history(log: Path, db_path: Path, limit: int) -> None:
    db = store.connect(db_path)
    added = store.ingest(db, log)
    print(f"{added} new events from {log} -> {db_path}")
    for row in store.history(db, limit):
        start = time.strftime("%Y-%m-%d %H:%M", time.localtime(row["first"]))
        minutes = (row["last"] - row["first"]) / 60
        print(f"  {row['session_id'][:8]}  {start}  {minutes:6.1f} min  prompts {row['prompts']:3}  "
              f"tools {row['tool_calls']:4}  subagents {row['subagents']:2}  permission prompts {row['permission_prompts']}")


def run_alerts(log: Path, root: Path, webhook: str | None, rules: Rules) -> None:
    usage = {}
    if root.is_dir():
        for sessions in scan_all(root).values():
            for s in sessions:
                usage[s.session_id] = s.total.total_input
    alerts = evaluate(live_map(log, stuck_after=rules.stuck_after), usage, time.time(), rules)
    new = Notifier(DEFAULT_ALERT_STATE, webhook).notify(alerts)
    print(f"{len(alerts)} active, {len(new)} new")


def main() -> None:
    parser = argparse.ArgumentParser(prog="watchtower")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("usage").add_argument("--projects", type=Path, default=DEFAULT_PROJECTS)
    sub.add_parser("map").add_argument("--log", type=Path, default=DEFAULT_LOG)
    hist = sub.add_parser("history")
    hist.add_argument("--log", type=Path, default=DEFAULT_LOG)
    hist.add_argument("--db", type=Path, default=DEFAULT_DB)
    hist.add_argument("--limit", type=int, default=20)
    sub.add_parser("tree").add_argument("otlp_json", type=Path)
    al = sub.add_parser("alerts")
    al.add_argument("--log", type=Path, default=DEFAULT_LOG)
    al.add_argument("--projects", type=Path, default=DEFAULT_PROJECTS)
    al.add_argument("--webhook", default=os.environ.get("WATCHTOWER_WEBHOOK"))
    al.add_argument("--token-budget", type=int, default=Rules.token_budget)
    serve = sub.add_parser("serve")
    serve.add_argument("--log", type=Path, default=DEFAULT_LOG)
    serve.add_argument("--projects", type=Path, default=DEFAULT_PROJECTS)
    serve.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.command == "usage":
        show_usage(args.projects)
    elif args.command == "map":
        show_map(args.log)
    elif args.command == "tree":
        for session, root in from_file(args.otlp_json).items():
            print(f"session {session[:8]}")
            print("\n".join(render(root, "  ")))
    elif args.command == "alerts":
        run_alerts(args.log, args.projects, args.webhook, Rules(token_budget=args.token_budget))
    elif args.command == "history":
        show_history(args.log, args.db, args.limit)
    else:
        server = make_server(args.log, args.projects, port=args.port)
        print(f"Live Map on http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
