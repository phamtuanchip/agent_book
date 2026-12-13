"""Lab 5 (Chapter 16): alerts. Turn the Live Map and token usage into a short list of things a human should act on.

Rules (each alert must lead to an action, Chapter 9):
    stuck         a session is `running` with no event for `stuck_after` seconds      -> look at it, maybe stop it
    waiting_long  a session has waited for the user for `waiting_after` seconds        -> answer it
    over_budget   a session's tokens read (input + cache) passed `token_budget`         -> check what it is doing

Each alert has a stable id (rule + session), so a notifier can send it once and stay quiet until it clears. The id
is also what an admin link carries (/alert/<id>, Chapter 15), never a command.
"""

from __future__ import annotations

import json
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Rules:
    stuck_after: float = 600
    waiting_after: float = 900
    token_budget: int = 20_000_000


@dataclass(frozen=True)
class Alert:
    id: str
    rule: str
    session_id: str
    message: str


def evaluate(sessions: list[dict], usage: dict[str, int], now: float, rules: Rules = Rules()) -> list[Alert]:
    """sessions: projector.live_map() output; usage: session_id -> total tokens read (transcripts)."""
    alerts = []
    for s in sessions:
        sid, quiet = s["session_id"], now - s["last_seen"]
        if s["state"] == "running" and quiet > rules.stuck_after:
            alerts.append(Alert(f"stuck-{sid}", "stuck", sid, f"{sid[:8]} running with no event for {quiet / 60:.0f} min"))
        if s["state"] == "waiting" and quiet > rules.waiting_after:
            alerts.append(Alert(f"waiting-{sid}", "waiting_long", sid, f"{sid[:8]} waiting for you for {quiet / 60:.0f} min"))
    for sid, tokens in usage.items():
        if tokens > rules.token_budget:
            alerts.append(Alert(f"budget-{sid}", "over_budget", sid, f"{sid[:8]} read {tokens:,} tokens"))
    return alerts


class Notifier:
    """Send each alert once; forget it when it clears, so it can fire again later."""

    def __init__(self, state_path: Path, webhook: str | None = None):
        self.state_path, self.webhook = Path(state_path), webhook

    def _load(self) -> set[str]:
        try:
            return set(json.loads(self.state_path.read_text()))
        except (OSError, ValueError):
            return set()

    def notify(self, alerts: list[Alert], send=None) -> list[Alert]:
        """Return the alerts that were new this time. `send` defaults to the webhook, or printing."""
        send = send or self._send
        active = {a.id for a in alerts}
        seen = self._load() & active                       # cleared alerts are forgotten
        new = [a for a in alerts if a.id not in seen]
        for alert in new:
            send(alert)
        self.state_path.write_text(json.dumps(sorted(seen | {a.id for a in new})))
        return new

    def _send(self, alert: Alert) -> None:
        if not self.webhook:
            print(f"ALERT {alert.rule}: {alert.message}")
            return
        request = urllib.request.Request(self.webhook, data=json.dumps(asdict(alert)).encode(),
                                         headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(request, timeout=10).close()
