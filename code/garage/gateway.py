"""Exercise 3 and 6 (Chapter 19, Chapters 14, 18): the reception desk. An HTTP gateway in front of the dispatcher.

    POST /jobs                  {"agent": ..., "prompt": ...}          -> 202 {"id": ...}
    GET  /jobs/<id>             status of one of *your* jobs
    GET  /jobs/<id>/events      its events from the ledger
    POST /jobs/<id>/approve     merge a job in `needs_approval`; role `approver`, and not the person who asked

Who is asking comes from a JWT that the identity proxy signs and the gateway verifies itself (the same check as the
admin service in Chapter 15): claims `sub` (person), `tenant`, `role`. The tenant is never read from the request
body. A job of another tenant answers 404, not 403, so ids cannot be probed.

Jobs run on one asyncio loop in a background thread; the HTTP threads only submit work and read the ledger.
"""

from __future__ import annotations

import asyncio
import json
import re
import sys
import threading
import time
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from admin.guard import Denied, verify_hs256  # noqa: E402

from .catalog import CatalogError  # noqa: E402
from .dispatcher import BudgetExceeded, Dispatcher, PolicyRefused  # noqa: E402
from .ledger import Ledger  # noqa: E402

JOB_PATH = re.compile(r"^/jobs/([0-9a-f]{12})(/events|/approve)?$")


class Gateway:
    def __init__(self, dispatcher: Dispatcher, ledger: Ledger, secret: bytes, audience: str = "garage",
                 required_approvals: dict[str, int] | None = None, approval_ttl_s: float = 72 * 3600,
                 clock=time.time):
        self.dispatcher, self.ledger, self.secret, self.audience = dispatcher, ledger, secret, audience
        # Chapter 14: risky agents need more than one approver; an approval request does not wait forever.
        self.required_approvals = required_approvals or {}
        self.approval_ttl_s, self.clock = approval_ttl_s, clock
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self.loop.run_forever, daemon=True)
        self.thread.start()

    def who(self, headers: dict[str, str]) -> dict:
        token = headers.get("authorization", "").removeprefix("Bearer ").strip()
        if not token:
            raise Denied(401, "no token")
        claims = verify_hs256(token, self.secret, self.audience)
        if not claims.get("sub") or not claims.get("tenant"):
            raise Denied(401, "token lacks sub or tenant")
        return claims

    def submit(self, claims: dict, agent: str, prompt: str) -> str:
        job = self.dispatcher.submit(claims["tenant"], agent, prompt)
        self.ledger.add_event(job.id, "job.submitted_by", {"sub": claims["sub"]})
        self.last = asyncio.run_coroutine_threadsafe(self.dispatcher.run_job(job), self.loop)
        return job.id

    def own_job(self, claims: dict, job_id: str) -> dict:
        job = self.ledger.job(job_id)
        if job is None or job["tenant"] != claims["tenant"]:
            raise Denied(404, "no such job")
        return job

    def approve(self, claims: dict, job_id: str) -> dict:
        job = self.own_job(claims, job_id)
        if claims.get("role") != "approver":
            raise Denied(403, "approver role required")
        submitter = next((d["sub"] for kind, d in self.ledger.events(job_id) if kind == "job.submitted_by"), None)
        if submitter == claims["sub"]:
            raise Denied(403, "the person who asked cannot approve (four eyes)")
        if job["status"] != "needs_approval":
            raise Denied(409, f"job is {job['status']}, not needs_approval")
        requested = self.ledger.event_time(job_id, "approval.requested") or 0.0
        if self.clock() - requested > self.approval_ttl_s:
            # A stale branch was reviewed against an old main; ask for a fresh run instead of merging it.
            self.ledger.add_event(job_id, "approval.expired", {"after_s": self.approval_ttl_s})
            self.ledger.set_status(job_id, "expired")
            raise Denied(410, "approval request expired; run the job again")
        workspace = self.dispatcher.workspace
        if workspace is None or not hasattr(workspace, "merge"):
            raise Denied(409, "no workspace to merge into")
        granted = [d["by"] for kind, d in self.ledger.events(job_id) if kind == "approval.granted"]
        if claims["sub"] in granted:
            raise Denied(409, "you already approved this job")
        self.ledger.add_event(job_id, "approval.granted", {"by": claims["sub"]})
        need = self.required_approvals.get(job["agent"], 1)
        if len(granted) + 1 < need:
            return {"status": "needs_approval", "approvals": len(granted) + 1, "required": need}
        commit = workspace.merge(job_id)
        self.ledger.add_event(job_id, "job.merged", {"commit": commit})
        self.ledger.set_status(job_id, "merged")
        return {"status": "merged", "commit": commit}

    def close(self) -> None:
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join(timeout=5)


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, gateway: Gateway, **kwargs):
        self.gateway = gateway
        super().__init__(*args, **kwargs)

    def handle_request(self, method: str) -> None:
        headers = {k.lower(): v for k, v in self.headers.items()}
        try:
            claims = self.gateway.who(headers)
            if method == "POST" and self.path == "/jobs":
                length = int(headers.get("content-length", "0"))
                if length > 100_000:
                    raise Denied(413, "too large")
                body = json.loads(self.rfile.read(length) or b"{}")
                job_id = self.gateway.submit(claims, str(body.get("agent", "")), str(body.get("prompt", "")))
                return self.reply(202, {"id": job_id})
            match = JOB_PATH.match(self.path)
            if not match:
                raise Denied(404, "not found")
            job_id, tail = match[1], match[2]
            if method == "GET" and tail is None:
                return self.reply(200, self.gateway.own_job(claims, job_id))
            if method == "GET" and tail == "/events":
                self.gateway.own_job(claims, job_id)
                return self.reply(200, [{"kind": k, "data": d} for k, d in self.gateway.ledger.events(job_id)])
            if method == "POST" and tail == "/approve":
                return self.reply(200, self.gateway.approve(claims, job_id))
            raise Denied(405, "method not allowed")
        except Denied as d:
            self.reply(d.status, {"error": d.reason})
        except CatalogError as e:
            self.reply(400, {"error": str(e)})
        except BudgetExceeded as e:
            self.reply(402, {"error": str(e)})
        except PolicyRefused as e:  # exercise 10: the tenant's contract does not include this agent
            self.reply(403, {"error": str(e)})
        except (ValueError, json.JSONDecodeError):
            self.reply(400, {"error": "bad request"})

    def do_GET(self) -> None:  # noqa: N802
        self.handle_request("GET")

    def do_POST(self) -> None:  # noqa: N802
        self.handle_request("POST")

    def reply(self, status: int, data) -> None:
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:
        pass


def make_server(gateway: Gateway, port: int = 8780) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, gateway=gateway))
