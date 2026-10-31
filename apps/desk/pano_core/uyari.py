"""Engine warnings for the desk's light warning layer (ILK-DENEYIM 3, web/uyari.js cases marked kaynak:'motor').

The engine knows things the screen does not (repeats, prices, locks, an agent stuck). After a person's write it
adds ``uyari: {no, n}`` to the answer; the desk shows it with the same card, its own rules decide whether it is
shown now (one per screen, 3 notes per session, 24 h quiet). Warnings an agent's action raises wait in a small
queue and ride on the person's next write (``GET /api/v2/uyari/motor`` peeks). Numbers are the case numbers of
web/uyari.js; no text here, the desk owns the words.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from difflib import SequenceMatcher
from typing import Any

from pano_core.kart import degistir, insan, oku, zaman, zarf

KUYRUK = "motor_uyarilari"
SESSIZ = timedelta(hours=24)  # the same case for the same thing is queued at most once a day
FIYAT_BAYAT_GUN = 30  # case 17: price table older than this
UCUZ_IS_TL = 20.0  # case 1: a job under this estimate does not need the strongest model (its text says "20")


def _norm(s: str) -> str:
    return " ".join(str(s).casefold().split())


def _plan_uyari(store: Any, req: dict[str, Any]) -> dict[str, Any] | None:
    """After POST /api/v2/plan/hayal: 3 = the same dream a third time, 4 = almost a copy, 17 = old price table."""
    h = _norm(req.get("hayal", ""))
    others = [_norm(p.get("hayal", "")) for p in oku(store, "planlar", [])[:-1]]  # the new plan is the last one
    same = sum(o == h for o in others)
    if same >= 2:
        return {"no": 3, "n": same + 1}
    if any(o != h and SequenceMatcher(None, o, h).ratio() >= 0.9 for o in others if o):
        return {"no": 4}
    from pano_core import fiyat

    days = (date.today() - date.fromisoformat(fiyat.tablo()["tarih"])).days
    return {"no": 17, "n": days} if days > FIYAT_BAYAT_GUN else None


def _onay_uyari(store: Any, result: dict[str, Any]) -> dict[str, Any] | None:
    """After POST /api/v2/plan/onayla: 2 = production cards wait for the frame (still frame first, then video)."""
    ids = {c["id"] for c in (result.get("data") or {}).get("cards", [])}
    # a card waiting for another card (bag_kilit) is plan order, not the frame lock
    locked = [
        c for c in oku(store, "kartlar", []) if c["id"] in ids and c.get("durum") == "kilitli" and c.get("kilit_acan")
    ]
    return {"no": 2, "n": len(locked)} if locked else None


def _pahali_uyari(store: Any, req: dict[str, Any]) -> dict[str, Any] | None:
    """After POST /api/v2/ajanlar/pahali: 1 = the job is small; the strongest model is not needed. Not said to a
    person whose care level for this card is "En iyisi" (OZEN finding 7: a cheap job is not an easy job)."""
    from rota_shared import ozen as ozen_tablo  # noqa: PLC0415

    from pano_core import dispatch  # noqa: PLC0415 - dispatch imports kart, as this module does

    k = next((c for c in oku(store, "kartlar", []) if c.get("id") == req.get("work_id")), None)
    if k is None or not ozen_tablo.deger("guclu_model_uyarisi", dispatch.ozen_coz(store, str(k["id"]))[0]):
        return None
    tl = float((k.get("tahmin") or {}).get("tl", 0) or 0)
    return {"no": 1} if tl < UCUZ_IS_TL else None


def kuyruga(store: Any, no: int, ref: str, n: Any = None) -> None:
    """Queue a warning an agent's action raised (the person sees it on the next write); once a day per case+ref."""
    now = datetime.fromisoformat(zaman())

    def fn(L: list[dict[str, Any]]) -> None:
        for u in L:
            if u["no"] == no and u.get("ref") == ref and now - datetime.fromisoformat(u["tarih"]) < SESSIZ:
                return
        L.append({"no": no, "n": n, "ref": ref, "tarih": zaman(), "goruldu": False})
        del L[:-200]

    degistir(store, KUYRUK, [], fn)


def _siradaki(store: Any) -> dict[str, Any] | None:
    if not any(not u.get("goruldu") for u in oku(store, KUYRUK, [])):
        return None  # nothing waiting: no write

    def fn(L: list[dict[str, Any]]) -> dict[str, Any] | None:
        for u in L:
            if not u.get("goruldu"):
                u["goruldu"] = True
                return {"no": u["no"], **({"n": u["n"]} if u.get("n") is not None else {})}
        return None

    out: dict[str, Any] | None = degistir(store, KUYRUK, [], fn)
    return out


def sonra(
    method: str, path: str, req: dict[str, Any], status: int, result: dict[str, Any], store: Any, actor: dict[str, Any]
) -> None:
    """Called by kart.cevapla after every engine answer; adds ``uyari`` to a person's write answer."""
    if method.upper() != "POST" or not isinstance(result, dict):
        return
    if not insan(actor):
        code = (result.get("error") or {}).get("code")
        if code in ("ATTEMPTS_EXHAUSTED", "LOOP_DETECTED"):  # case 12: the agent got stuck at the same place
            kuyruga(store, 12, str(req.get("work_id") or req.get("step_id") or path))
        return
    if status != 200:
        return
    u = None
    if path == "/api/v2/plan/hayal":
        u = _plan_uyari(store, req)
    elif path == "/api/v2/plan/onayla":
        u = _onay_uyari(store, result)
    elif path == "/api/v2/ajanlar/pahali":
        u = _pahali_uyari(store, req)
    u = u or _siradaki(store)
    if u:
        result["uyari"] = u


def motor(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/uyari/motor: the next waiting warning for the person, or null (a read never writes; the
    person's next write marks it seen)."""
    u = next((u for u in oku(store, KUYRUK, []) if not u.get("goruldu")), None) if insan(actor) else None
    return zarf({"uyari": {"no": u["no"], **({"n": u["n"]} if u.get("n") is not None else {})} if u else None})


ROUTES = {("GET", "/api/v2/uyari/motor"): motor}
