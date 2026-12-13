"""Labs 3-4 (Chapter 16): a read-only web page for the Live Map, stdlib only.

GET /               a small HTML page that refreshes itself every few seconds
GET /api/sessions   the Live Map as JSON (projector.live_map)
GET /api/usage      token usage per session and subagent (transcripts.scan_all)

It only reads files. It never starts, stops or steers an agent, and it binds to 127.0.0.1 by default: put it behind
an identity proxy before exposing it anywhere (Lab 6, Chapter 7).
"""

from __future__ import annotations

import json
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .projector import live_map
from .transcripts import scan_all

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Live Map</title>
<style>
body{font:14px/1.4 system-ui,sans-serif;margin:16px;background:#0f172a;color:#e2e8f0}
.s{border:1px solid #334155;border-radius:10px;padding:8px 12px;margin:8px 0;background:#1e293b}
.st{font-weight:bold;padding:1px 8px;border-radius:8px;margin-right:8px}
.running{background:#065f46}.waiting{background:#92400e}.idle{background:#334155}.ended{background:#1f2937;color:#94a3b8}
.stuck{background:#991b1b}
ul{margin:4px 0 0 18px;padding:0}small{color:#94a3b8}
</style></head><body>
<h2>Live Map</h2><div id="m">loading…</div>
<script>
const fmt = t => t ? new Date(t * 1000).toLocaleTimeString() : "";
async function tick() {
  const sessions = await (await fetch("api/sessions")).json();
  document.getElementById("m").innerHTML = sessions.length ? sessions.map(s => `
    <div class="s"><span class="st ${s.stuck ? "stuck" : s.state}">${s.stuck ? "stuck?" : s.state}</span>
      <b>${s.session_id.slice(0, 8)}</b> <small>${s.cwd} · last ${fmt(s.last_seen)} · ${s.tool_calls} tool calls
      ${s.last_tool ? "· " + s.last_tool : ""}</small>
      <ul>${s.subagents.map(a => `<li><span class="st ${a.state === "done" ? "ended" : "running"}">${a.state}</span>
        ${a.agent_type || "agent"} <small>${a.agent_id.slice(0, 10)} · ${a.tool_calls} tool calls
        ${a.last_tool ? "· " + a.last_tool : ""}</small></li>`).join("")}</ul></div>`).join("")
    : "No sessions yet: register code/hooks/observe.py and start Claude Code.";
}
tick(); setInterval(tick, 3000);
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, log_path: Path, projects_root: Path, **kwargs):
        self.log_path, self.projects_root = log_path, projects_root
        super().__init__(*args, **kwargs)

    def do_GET(self) -> None:  # noqa: N802 (http.server naming)
        path = self.path.split("?", 1)[0]
        if path == "/":
            self.reply(200, "text/html; charset=utf-8", PAGE.encode())
        elif path == "/api/sessions":
            self.reply_json(live_map(self.log_path))
        elif path == "/api/usage":
            usage = {}
            if self.projects_root.is_dir():
                for project, sessions in scan_all(self.projects_root).items():
                    usage[project] = [{"session_id": s.session_id, "total": vars(s.total) | {"total_input": s.total.total_input},
                                       "subagents": {k: vars(v) for k, v in s.subagents.items()}} for s in sessions]
            self.reply_json(usage)
        else:
            self.reply(404, "text/plain", b"not found")

    def do_POST(self) -> None:  # noqa: N802
        self.reply(405, "text/plain", b"read-only")

    def reply_json(self, data) -> None:
        self.reply(200, "application/json", json.dumps(data).encode())

    def reply(self, code: int, kind: str, body: bytes) -> None:
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:  # keep the terminal quiet
        pass


def make_server(log_path: Path, projects_root: Path, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    handler = partial(Handler, log_path=Path(log_path), projects_root=Path(projects_root))
    return ThreadingHTTPServer((host, port), handler)
