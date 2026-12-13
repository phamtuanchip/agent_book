"""Chapter 15: the admin service. A separate process from the read-only dashboard (watchtower).

    GET  /                 the page (needs a valid identity); embeds the CSRF token
    GET  /api/actions      the allowlisted actions
    GET  /alert/<id>       which action an alert maps to (JSON); the page pre-selects it
    POST /api/run          {"action": ..., "args": {...}, "csrf": ...}  needs Origin + CSRF as well

It listens on 127.0.0.1 only; the identity proxy is the only way in from outside.
"""

from __future__ import annotations

import json
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .actions import ActionError, Actions
from .audit import Audit
from .guard import Denied, Guard

PAGE = """<!doctype html><meta charset=utf-8><title>Admin</title>
<style>body{font:15px system-ui;background:#0f172a;color:#e2e8f0;margin:2rem}select,input,button{font:inherit}
pre{background:#1e293b;padding:1rem;border-radius:8px;white-space:pre-wrap}</style>
<h1>Admin</h1><p>Signed in as <b>__EMAIL__</b>. Every action is logged.</p>
<select id=a></select> <input id=arg placeholder=argument> <button id=go>Run</button><pre id=out></pre>
<script>
const csrf="__CSRF__";
fetch('/api/actions').then(r=>r.json()).then(list=>{for(const x of list){const o=document.createElement('option');
o.value=x.name;o.textContent=x.name+' - '+x.description;o.dataset.param=x.params[0]||'';a.append(o)}
const m=location.hash.match(/^#alert=([\\w-]+)$/);if(m)fetch('/alert/'+m[1]).then(r=>r.json()).then(p=>{a.value=p.action;
arg.value=Object.values(p.args)[0]||''})});
go.onclick=()=>{const o=a.selectedOptions[0],args={};if(o.dataset.param)args[o.dataset.param]=arg.value;
fetch('/api/run',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({action:a.value,args,csrf})})
.then(r=>r.json()).then(j=>out.textContent=j.output||j.error)};
</script>"""


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, guard: Guard, actions: Actions, audit: Audit, **kwargs):
        self.guard, self.actions, self.audit = guard, actions, audit
        super().__init__(*args, **kwargs)

    def headers_dict(self) -> dict[str, str]:
        return {k.lower(): v for k, v in self.headers.items()}

    def do_GET(self) -> None:  # noqa: N802
        try:
            email = self.guard.identity(self.headers_dict())
        except Denied as d:
            return self.reply(d.status, {"error": d.reason})
        if self.path == "/":
            page = PAGE.replace("__EMAIL__", email).replace("__CSRF__", self.guard.csrf_token(email))
            return self.send(200, "text/html; charset=utf-8", page.encode())
        if self.path == "/api/actions":
            return self.reply(200, [{"name": a.name, "description": a.description, "params": list(a.params)}
                                    for a in self.actions.table().values()])
        if self.path.startswith("/alert/"):
            try:
                action, args = self.actions.for_alert(self.path.removeprefix("/alert/"))
            except ActionError as e:
                return self.reply(404, {"error": str(e)})
            return self.reply(200, {"action": action, "args": args})
        self.reply(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        headers = self.headers_dict()
        email = ""
        try:
            email = self.guard.identity(headers)
            if self.path != "/api/run":
                raise Denied(404, "not found")
            length = int(headers.get("content-length", "0"))
            if length > 10_000:
                raise Denied(413, "too large")
            body = json.loads(self.rfile.read(length) or b"{}")
            self.guard.check_write(headers, email, body.get("csrf", ""))
            action, args = str(body.get("action", "")), body.get("args") or {}
            if not isinstance(args, dict):
                raise Denied(400, "args must be an object")
        except Denied as d:
            self.audit.write(who=email or None, action=None, outcome="denied", reason=d.reason)
            return self.reply(d.status, {"error": d.reason})
        except (ValueError, json.JSONDecodeError):
            return self.reply(400, {"error": "bad request"})
        self.audit.write(who=email, action=action, args=args, outcome="attempt")
        try:
            output = self.actions.run(action, args)
        except ActionError as e:
            self.audit.write(who=email, action=action, args=args, outcome="refused", reason=str(e))
            return self.reply(400, {"error": str(e)})
        except Exception as e:  # noqa: BLE001 - the audit must record any failure
            self.audit.write(who=email, action=action, args=args, outcome="failed", reason=type(e).__name__)
            return self.reply(500, {"error": "action failed"})
        self.audit.write(who=email, action=action, args=args, outcome="ok")
        self.reply(200, {"output": output})

    def reply(self, status: int, data) -> None:
        self.send(status, "application/json", json.dumps(data).encode())

    def send(self, status: int, kind: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'unsafe-inline'; "
                                                    "style-src 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:
        pass


def make_server(guard: Guard, actions: Actions, audit: Audit, port: int = 8766) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, guard=guard, actions=actions, audit=audit))
