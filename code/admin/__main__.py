"""python -m admin   (from the code/ folder)

Configuration comes from the environment, never from the repository:
  ADMIN_JWT_SECRET   shared secret with the identity proxy (HS256 in this sample)
  ADMIN_AUDIENCE     expected `aud` claim
  ADMIN_EMAILS       comma-separated allowlist
  ADMIN_ORIGIN       the public origin of the page, e.g. https://admin.example.com
  ADMIN_LOG_DIR      folder whose logs tail_log may read
  ADMIN_SERVICES     comma-separated services restart may touch
  ADMIN_KILL_FILE    if this file exists, everything is refused (default ~/.admin-disabled)
  ADMIN_AUDIT        audit log (default ~/.admin-audit.jsonl)
  ADMIN_LIVE=1       really restart services (default: dry run)
"""

import os
import sys
from pathlib import Path

from .actions import Actions
from .audit import Audit
from .guard import Guard
from .server import make_server


def main() -> None:
    env = os.environ
    if not env.get("ADMIN_JWT_SECRET") or not env.get("ADMIN_EMAILS"):
        sys.exit("set ADMIN_JWT_SECRET and ADMIN_EMAILS (see python -m admin --help in __main__.py)")
    guard = Guard(env["ADMIN_JWT_SECRET"].encode(), env.get("ADMIN_AUDIENCE", "admin"),
                  frozenset(e.strip().lower() for e in env["ADMIN_EMAILS"].split(",") if e.strip()),
                  env.get("ADMIN_ORIGIN", "http://127.0.0.1:8766"),
                  Path(env.get("ADMIN_KILL_FILE", Path.home() / ".admin-disabled")))
    actions = Actions(Path(env.get("ADMIN_LOG_DIR", "/var/log")),
                      frozenset(s for s in env.get("ADMIN_SERVICES", "").split(",") if s),
                      dry_run=env.get("ADMIN_LIVE") != "1")
    audit = Audit(Path(env.get("ADMIN_AUDIT", Path.home() / ".admin-audit.jsonl")))
    print("admin on http://127.0.0.1:8766 (behind your identity proxy only); kill switch:", guard.kill_file)
    make_server(guard, actions, audit).serve_forever()


if __name__ == "__main__":
    main()
