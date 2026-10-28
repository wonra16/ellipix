"""Wake-up (Paperclip gap 1): a waiting agent is woken by an event instead of polling the board.

Events: a card assigned to an agent, a question the agent asked was answered, an approval it asked for was decided.
Each event carries only ids and a kind (no free text), so nothing a person typed reaches the agent this way; the
agent reads the card or the answer through the usual tools.

- Stored in the workspace store (``uyandirma``, last ``KEEP``), so every process of a cloud workspace sees it.
- ``GET /api/v2/uyan?son=<last no>&bekle=<seconds>`` answers at once when newer events exist, otherwise waits up
  to ``bekle`` (max ``MAX_WAIT``) and answers when one arrives; an empty answer means "nothing yet, ask again".
- An agent only sees events addressed to its own connection id or to everyone (``*``); a person sees all.
"""

from __future__ import annotations

import threading
import time
from typing import Any

from pano_core.kart import Hata, adim, degistir, insan, oku, zaman, zarf

KEY = "uyandirma"
KEEP = 200
MAX_WAIT = 25
_COND = threading.Condition()


def ekle(L: list[dict[str, Any]], tur: str, ref: str, hedef: str = "*") -> dict[str, Any]:
    """Append one event to the list in place (the cloud's Telegram answer uses this too)."""
    e = {"no": (L[-1]["no"] + 1) if L else 1, "tur": tur, "ref": str(ref)[:80], "hedef": hedef or "*", "tarih": zaman()}
    L.append(e)
    del L[:-KEEP]
    return e


def yaz(store: Any, tur: str, ref: str, hedef: str = "*") -> dict[str, Any]:
    """Record one event and wake every waiting reader in this process."""
    e: dict[str, Any] = degistir(store, KEY, [], lambda L: ekle(L, tur, ref, hedef))
    with _COND:
        _COND.notify_all()
    return e


def hedef_of(L: list[dict[str, Any]], rid: str) -> str:
    """Who asked: the waiting agent's id from a question or approval record, else everyone."""
    x = next((x for x in L if isinstance(x, dict) and x.get("id") == rid), None)
    return str((x or {}).get("kimden") or "*")


def _bul(store: Any, kimden_list: str, rid: str) -> str:
    return hedef_of(oku(store, kimden_list, []), rid)


def sonra(method: str, path: str, req: dict[str, Any], status: int, store: Any) -> None:
    """Called after a successful write (engine and legacy desk writes); maps the write to a wake-up event."""
    if method.upper() != "POST" or status != 200:
        return
    if path == "/api/v2/kart/ata" and req.get("kim") == "ajan":
        yaz(store, "atandi", str(req.get("work_id") or ""), str(req.get("baglanti") or "*"))
    elif path == "/api/kaydet" and req.get("liste") == "sorular" and "cevap" in (req.get("alanlar") or {}):
        rid = str(req.get("id") or "")
        yaz(store, "cevaplandi", rid, _bul(store, "sorular", rid))
    elif path == "/api/v2/onay" and req.get("karar") in ("onayla", "reddet"):
        rid = str(req.get("id") or "")
        yaz(store, "onaylandi" if req["karar"] == "onayla" else "reddedildi", rid, _bul(store, "onaylar_v2", rid))
    elif path == "/api/v2/plan/onayla":
        yaz(store, "onaylandi", str(req.get("plan_id") or req.get("id") or "plan"))


def _benim(store: Any, actor: dict[str, Any], son: int) -> list[dict[str, Any]]:
    me = str(actor.get("id") or "")
    return [
        {k: e[k] for k in ("no", "tur", "ref", "tarih")}
        for e in oku(store, KEY, [])
        if e["no"] > son and (insan(actor) or e.get("hedef") in ("*", me))
    ]


def uyan(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/uyan: events after ``son``; waits up to ``bekle`` seconds when there are none yet."""
    try:
        son = int(req.get("son") or 0)
        bekle = min(max(float(req.get("bekle") or 0), 0.0), MAX_WAIT)
    except (TypeError, ValueError) as e:
        raise Hata("INVALID_INPUT", "son must be an integer and bekle a number of seconds.", field="son") from e
    end = time.monotonic() + bekle
    while True:
        got = _benim(store, actor, son)
        left = end - time.monotonic()
        if got or left <= 0:
            break
        with _COND:  # shortcut: another process's write is seen on the next 1 s re-read, not instantly
            _COND.wait(min(left, 1.0))
    last = got[-1]["no"] if got else son
    return zarf(
        {"events": got, "son": last},
        next_step=adim("wait_for_event", "Read the card or answer by its ref, then wait again.", son=last),
    )


ROUTES = {("GET", "/api/v2/uyan"): uyan}
