"""Chapter 15: the locks on the service hatch. Every check here runs on every request, before any action.

1. Identity: the identity proxy in front of the service signs a JWT; the service verifies it itself ("verify at the
   origin"), so a request that bypasses the proxy is still refused. This sample verifies HS256 with the standard
   library to stay dependency-free; real identity proxies sign with RS256/ES256 and publish keys (JWKS): use a
   maintained JWT library for those and keep the same checks (signature, expiry, audience, allowlist).
2. Allowlist: a valid identity is not enough; the e-mail must be on the owner's list.
3. Origin + CSRF: state-changing requests must come from our own page (Origin header) and carry a token bound to the
   identity, so another site cannot make the browser act on the owner's behalf.
4. Kill switch: if the kill file exists, every request is refused with 503 until a human removes it.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from pathlib import Path


class Denied(Exception):
    def __init__(self, status: int, reason: str):
        super().__init__(reason)
        self.status, self.reason = status, reason


def _b64decode(part: str) -> bytes:
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def sign_hs256(claims: dict, secret: bytes) -> str:
    """Make a token, for tests and local development only (the proxy does this in production)."""
    header = _b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    body = _b64encode(json.dumps(claims).encode())
    sig = hmac.new(secret, f"{header}.{body}".encode(), hashlib.sha256).digest()
    return f"{header}.{body}.{_b64encode(sig)}"


def verify_hs256(token: str, secret: bytes, audience: str, now: float | None = None) -> dict:
    try:
        header_b64, body_b64, sig_b64 = token.split(".")
        header = json.loads(_b64decode(header_b64))
        claims = json.loads(_b64decode(body_b64))
        sig = _b64decode(sig_b64)
    except (ValueError, json.JSONDecodeError):
        raise Denied(401, "malformed token") from None
    if header.get("alg") != "HS256":          # never let the token choose its own algorithm ("none", ...)
        raise Denied(401, "unexpected algorithm")
    expected = hmac.new(secret, f"{header_b64}.{body_b64}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(sig, expected):
        raise Denied(401, "bad signature")
    now = time.time() if now is None else now
    if not isinstance(claims.get("exp"), (int, float)) or claims["exp"] < now:
        raise Denied(401, "expired")
    if claims.get("aud") != audience:
        raise Denied(401, "wrong audience")
    return claims


@dataclass
class Guard:
    secret: bytes
    audience: str
    allowed_emails: frozenset[str]
    origin: str                      # e.g. "https://admin.example.com"
    kill_file: Path

    def identity(self, headers: dict[str, str], now: float | None = None) -> str:
        """Who is asking, or Denied. Runs for every request, GET included."""
        if self.kill_file.exists():
            raise Denied(503, "kill switch is on")
        token = headers.get("authorization", "").removeprefix("Bearer ").strip()
        if not token:
            raise Denied(401, "no token")
        email = str(verify_hs256(token, self.secret, self.audience, now).get("email", "")).lower()
        if email not in self.allowed_emails:
            raise Denied(403, "not on the allowlist")
        return email

    def csrf_token(self, email: str) -> str:
        return hmac.new(self.secret, f"csrf:{email}".encode(), hashlib.sha256).hexdigest()

    def check_write(self, headers: dict[str, str], email: str, token: str) -> None:
        """Extra checks for requests that change something."""
        if headers.get("origin") != self.origin:
            raise Denied(403, "wrong origin")
        if not hmac.compare_digest(token or "", self.csrf_token(email)):
            raise Denied(403, "bad csrf token")
