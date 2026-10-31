"""Who is asking (same rule as rota_api.local, audit K1).

- A request is the human owner ONLY when it carries the HttpOnly + SameSite=Strict cookie the server sets.
- Tur 2a (BAGLANTI-MIMARISI f, P15): on a desk with the local key the cookie comes ONLY through a one-time opening
  ticket (``ticket``): whoever started the desk holds its window key (``ROTA_PENCERE``, handed over in memory, never
  written to a file), and a ticket is that key's signature over a time and a random word. Sec-Fetch-* headers can be
  typed by anyone (an agent's Bash, curl), so there they give nothing. Without a key (sample, tests) the old
  page-load rule stays.
- Any other request (curl, scripts, an agent, a header X-Kim) is an agent. An agent never decides.
- Tur 1 (audit 1c): where the desk has a local agent key (``ROTA_AGENT_TOKEN``, the desktop install), an agent must
  carry it as ``Authorization: Bearer <key>``; a request with neither the cookie nor the key is a stranger.
"""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import time
from collections.abc import Mapping
from typing import Any

COOKIE = "rota_insan"  # server.configure adds the port (cookie_name)


def cookie_name(port: int) -> str:
    """A browser keeps one cookie jar per host, not per port: desks sharing a name sign each other out (Y41)."""
    return f"rota_insan_{port}"


def new_secret() -> str:
    return secrets.token_urlsafe(32)


TICKET_SECONDS = 120


def _sign(key: str, body: str) -> str:
    return hmac.new(key.encode(), body.encode(), hashlib.sha256).hexdigest()


def ticket(key: str, now: float | None = None) -> str:
    """A one-time opening ticket for the window (or `ellipix open`): ``<time>.<random>.<signature>``."""
    body = f"{int(time.time() if now is None else now)}.{secrets.token_urlsafe(18)}"
    return f"{body}.{_sign(key, body)}"


def ticket_ok(key: str, given: str, used: set[str], seconds: int = TICKET_SECONDS) -> bool:
    """Signed by this desk's window key, at most ``seconds`` old, and never seen before (``used`` remembers)."""
    ts, _, rest = given.partition(".")
    nonce, _, sig = rest.rpartition(".")
    if len(key) < 32 or not ts.isdigit() or not nonce or given in used:
        return False
    if not hmac.compare_digest(sig, _sign(key, f"{ts}.{nonce}")) or abs(time.time() - int(ts)) > seconds:
        return False
    used.add(given)
    return True


def is_browser_page_load(headers: Mapping[str, str]) -> bool:
    h = {k.lower(): v for k, v in headers.items()}
    return (
        h.get("sec-fetch-mode") == "navigate"
        and h.get("sec-fetch-dest") == "document"
        and h.get("sec-fetch-site") in {"none", "same-origin"}
    )


def cookie_header(secret: str) -> str:
    return f"{COOKIE}={secret}; Path=/; HttpOnly; SameSite=Strict"


def _cookie(headers: Mapping[str, str]) -> str:
    raw = next((v for k, v in headers.items() if k.lower() == "cookie"), "")
    m = re.search(rf"(?:^|;\s*){COOKIE}=([^;]+)", raw)
    return m.group(1) if m else ""


def _bearer(headers: Mapping[str, str]) -> str:
    raw = next((v for k, v in headers.items() if k.lower() == "authorization"), "")
    return raw[7:].strip() if raw[:7].lower() == "bearer " else ""


def resolve(
    headers: Mapping[str, str], secret: str, agent_key: str = "", previous: tuple[str, ...] = ()
) -> dict[str, Any]:
    """{"kind": "human" | "agent" | "stranger", "id": str}. Only a cookie this desk set is the person (G-03)."""
    given = _cookie(headers)
    if secret and hmac.compare_digest(given, secret):
        return {"kind": "human", "id": "sen"}
    # hata avi O2: a desk without the local key that restarted keeps the person whose open page holds the cookie of its
    # previous run (the secret it saved, server.main); any other cookie value is not the person (G-03)
    if given and not agent_key and any(len(p) >= 32 and hmac.compare_digest(given, p) for p in previous):
        return {"kind": "human", "id": "sen"}
    if agent_key and not hmac.compare_digest(_bearer(headers).encode(), agent_key.encode()):
        return {"kind": "stranger", "id": "yabanci"}
    name = next((v for k, v in headers.items() if k.lower() == "x-kim"), "")
    # G-02: "id" is what the agent calls itself; "anahtar" is the key it proved it holds (the limits count on it)
    key = _bearer(headers)
    held = "k:" + hashlib.sha256(key.encode()).hexdigest()[:16] if key else "anahtarsiz"
    return {"kind": "agent", "id": re.sub(r"[^\w .:-]", "", name)[:40].strip() or "ajan", "anahtar": held}


def is_human(actor: Mapping[str, Any]) -> bool:
    return actor.get("kind") == "human"


def is_stranger(actor: Mapping[str, Any]) -> bool:
    return actor.get("kind") == "stranger"
