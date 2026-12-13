"""Chapter 15: what the hatch can do. A fixed list of named actions, never a command string from the request.

The real case study used a full web terminal (a local PTY in tmux). This sample keeps the same guard and audit around
an allowlist of actions, which is the safer default for a book and for most teams: widen to a terminal only when the
list keeps growing and the guard, audit and kill switch are proven.

Alerts link to actions by id: /alert/<alert_id> opens the page with the matching action pre-selected. A URL carries an
alert id, never a command, so a link in a chat or an e-mail cannot make the owner run something they did not read.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

NAME = re.compile(r"^[a-z0-9][a-z0-9_.-]{0,63}$")


class ActionError(Exception):
    pass


@dataclass
class Action:
    name: str
    description: str
    run: Callable[[dict], str]
    params: tuple[str, ...] = ()


@dataclass
class Actions:
    log_dir: Path
    services: frozenset[str]
    dry_run: bool = True                      # restart prints the command instead of running it
    alerts: dict[str, tuple[str, dict]] = field(default_factory=dict)   # alert id -> (action, args)

    def table(self) -> dict[str, Action]:
        return {
            "tail_log": Action("tail_log", "Last 200 lines of a log file in the log folder", self.tail_log, ("name",)),
            "disk_usage": Action("disk_usage", "Free space on the log folder's disk", self.disk_usage),
            "restart": Action("restart", "Restart one allowlisted service", self.restart, ("service",)),
        }

    def run(self, name: str, args: dict) -> str:
        action = self.table().get(name)
        if action is None:
            raise ActionError(f"unknown action {name!r}")
        unexpected = set(args) - set(action.params)
        if unexpected:
            raise ActionError(f"unexpected arguments {sorted(unexpected)}")
        return action.run(args)

    def tail_log(self, args: dict) -> str:
        name = str(args.get("name", ""))
        if not NAME.match(name):                  # no "/", no "..", no hidden files
            raise ActionError("bad log name")
        path = (self.log_dir / name).resolve()
        if path.parent != self.log_dir.resolve() or not path.is_file():
            raise ActionError("no such log")
        return "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-200:])

    def disk_usage(self, args: dict) -> str:
        usage = shutil.disk_usage(self.log_dir)
        return f"free {usage.free / 2**30:.1f} GiB of {usage.total / 2**30:.1f} GiB"

    def restart(self, args: dict) -> str:
        service = str(args.get("service", ""))
        if service not in self.services:
            raise ActionError("service not on the allowlist")
        command = ["systemctl", "restart", service]   # an argument list: no shell, nothing to inject into
        if self.dry_run:
            return "dry run: " + " ".join(command)
        done = subprocess.run(command, capture_output=True, text=True, timeout=60)
        return f"exit {done.returncode}"

    def for_alert(self, alert_id: str) -> tuple[str, dict]:
        if alert_id not in self.alerts:
            raise ActionError("unknown alert")
        return self.alerts[alert_id]
