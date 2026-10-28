"""Google Calendar (#99; vision 6.20, sec. 5 rule 10, sec. 14.7): read only busy/free, write only to a separate
"Ellipix" calendar, one approval card per block, never move anything silently.

- Scopes: ``calendar.freebusy`` (busy times of the main calendar, never titles or guests) and
  ``calendar.app.created`` (only calendars this app created). Nothing else of the person's calendar is reachable.
- The Google client is the one set up for Drive (``drive.kurulum``: built-in slot or the person's own id); the owner
  turns on the Calendar API in the same Google Cloud project and adds the two scopes to the consent screen. The
  refresh token lives only in the keychain (``takvim_yenileme``).
- ``oner`` (MCP v2 ``calendar_propose``): reads busy/free for the day's working hours, keeps the first free slot as
  a shadow block here (``golge``) and puts ONE approval card on Today. Nothing is written to Google yet.
- The person approves -> ``yaz``: busy/free is read again for that slot. Still free: one event in the Ellipix
  calendar (made on first use). Busy now: nothing is moved, the block turns ``cakisti`` and a new proposal (a new
  card) is made. A rejected card turns the block ``reddedildi``. Existing events are never changed or moved.
"""

from __future__ import annotations

import re
import threading
import time
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import quote

from pano_core import drive
from pano_core.kart import Hata, degistir, m, oku, yeni_id, zaman, zarf

KAYIT = "takvim_google"
KASA = "takvim"
SCOPES = "https://www.googleapis.com/auth/calendar.freebusy https://www.googleapis.com/auth/calendar.app.created"
API = {"api": "https://www.googleapis.com/calendar/v3"}  # tests point it at a fake Google on 127.0.0.1
# shortcut: working hours are fixed 09-18 for everyone, upgrade when Settings stores the person's own hours
GUN = ("09:00", "18:00")
TAKVIM_ADI = "Ellipix"
_JETON: dict[str, Any] = {}
_KILIT = threading.Lock()


def _erisim(store: Any) -> str:
    with _KILIT:
        if _JETON.get("deger") and _JETON.get("bitis", 0) > time.time() + 60:
            return str(_JETON["deger"])
    yenileme = drive._kasa_oku(KASA)
    if not yenileme:
        raise Hata("NOT_CONNECTED", "Google Calendar is not connected.", status=409)
    k = drive.kurulum(store)
    j = drive._istek(
        drive.GOOGLE["token"],
        {"grant_type": "refresh_token", "refresh_token": yenileme, "client_id": k["istemci_kimligi"],
         "client_secret": k["istemci_sirri"]},
    )  # fmt: skip
    with _KILIT:
        _JETON.update(deger=j.get("access_token", ""), bitis=time.time() + int(j.get("expires_in", 3600)))
    return str(_JETON["deger"])


def _dolu(jeton: str, bas: datetime, bit: datetime) -> list[tuple[datetime, datetime]]:
    """Busy times of the main calendar between two moments (freeBusy: no titles, no guests)."""
    j = drive._istek(
        API["api"] + "/freeBusy",
        jeton=jeton,
        govde={"timeMin": bas.isoformat(), "timeMax": bit.isoformat(), "items": [{"id": "primary"}]},
    )
    out = []
    for b in ((j.get("calendars") or {}).get("primary") or {}).get("busy") or []:
        try:
            out.append((datetime.fromisoformat(b["start"]), datetime.fromisoformat(b["end"])))
        except (KeyError, ValueError):
            continue
    return out


def _kendi(store: Any) -> list[tuple[datetime, datetime]]:
    """Our own blocks (waiting or written): the Ellipix calendar is not in the main calendar's busy/free."""
    out = []
    for b in (oku(store, KAYIT, {}) or {}).get("bloklar") or []:
        if b.get("durum") in ("golge", "yazildi"):
            s_ = datetime.fromisoformat(b["bas"])
            out.append((s_, s_ + timedelta(minutes=int(b["dakika"]))))
    return out


def bos_aralik(dolu: list[tuple[datetime, datetime]], bas: datetime, bit: datetime, dakika: int) -> datetime | None:
    """The first start inside [bas, bit] where ``dakika`` minutes touch no busy time."""
    t = bas
    for b, e in sorted(dolu):
        if t + timedelta(minutes=dakika) <= b:
            return t
        t = max(t, e)
    return t if t + timedelta(minutes=dakika) <= bit else None


def _gun(req: dict[str, Any]) -> tuple[datetime, datetime]:
    gun = str(req.get("gun") or "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", gun):
        raise Hata("INVALID_INPUT", "gun is a date (YYYY-MM-DD).", field="gun")
    tz = datetime.now().astimezone().tzinfo  # the person's own computer clock
    a = datetime.fromisoformat(f"{gun}T{GUN[0]}").replace(tzinfo=tz)
    return a, datetime.fromisoformat(f"{gun}T{GUN[1]}").replace(tzinfo=tz)


# ---------------------------------------------------------------- routes
def durum(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/takvim-google/durum: kurulum | hazir | bekliyor | bagli, and the blocks (never a secret)."""
    d = oku(store, KAYIT, {}) or {}
    bagli = bool(d.get("bagli")) and bool(drive._kasa_oku(KASA))
    with drive._KILIT:
        bekliyor = bool(drive._AKIS.get("state")) and drive._AKIS.get("kayit") == KAYIT
    e = drive.eksik(store)
    hal = "kurulum" if e else "bagli" if bagli else "bekliyor" if bekliyor else "hazir"
    return zarf({"durum": hal, "eksik": e, "bloklar": (d.get("bloklar") or [])[-10:], "takvim": bool(d.get("takvim"))})


def bagla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    if drive.eksik(store):
        raise Hata("SETUP_REQUIRED", "Google needs its set-up first.", data={"eksik": drive.eksik(store)})
    return drive.bagla(store, actor, req, kapsam=SCOPES, kayit=KAYIT, kasa=KASA)


def kaldir(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    with _KILIT:
        _JETON.clear()
    return drive.kaldir(store, actor, req, kayit=KAYIT, kasa=KASA)


def oner(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/takvim-google/oner {baslik, dakika, gun, proje?}: a shadow block + one approval card.
    An agent may propose (it never decides); the write waits for the person's yes."""
    baslik = str(req.get("baslik") or "").strip()[:120]
    if not baslik:
        raise Hata("MISSING_FIELD", "What is the time for?", field="baslik")
    dakika = int(req.get("dakika") or 60)
    if not 15 <= dakika <= 480:
        raise Hata("INVALID_INPUT", "dakika is 15-480.", field="dakika")
    bas, bit = _gun(req)
    slot = bos_aralik(_dolu(_erisim(store), bas, bit) + _kendi(store), bas, bit, dakika)
    if slot is None:
        raise Hata("NOT_FOUND", "No free time that day.", status=409)
    return zarf(_golge(store, baslik, dakika, slot, str(req.get("proje") or "") or None))


def _golge(store: Any, baslik: str, dakika: int, slot: datetime, proje: Any) -> dict[str, Any]:
    blok = {"id": yeni_id("tkv", 8), "baslik": baslik, "bas": slot.isoformat(), "dakika": dakika,
            "durum": "golge", "proje": proje, "tarih": zaman()}  # fmt: skip
    saat = slot.strftime("%Y-%m-%d %H:%M")
    kart = {
        "id": yeni_id("apr", 10),
        "baslik": m("takvim_kart", baslik=baslik, saat=saat, dakika=dakika),
        "eylem": "takvim",
        "yuk": {"blok": blok["id"]},
        "neden": m("takvim_neden"),
        "durum": "bekliyor",
        "kim": "sahibi",
        "proje": proje,
        "tarih": zaman(),
    }
    blok["onay"] = kart["id"]
    # the card first: a block always names a card that is already there (a reader never meets a block without one)
    degistir(store, "onaylar_v2", [], lambda L: L.append(kart))
    degistir(store, KAYIT, {}, lambda d: d.setdefault("bloklar", []).append(blok))
    return {"blok": blok, "onay": kart["id"]}


def karar_sonrasi(store: Any, kart_id: str) -> dict[str, Any] | None:
    """Called after a card decision on the desk: an approved calendar card writes its block (or, if the slot was
    taken meanwhile, makes a new proposal); a rejected one closes it. None when the card is not a calendar card."""
    kart = next((o for o in oku(store, "onaylar_v2", []) if o.get("id") == kart_id), None)
    if not kart or kart.get("eylem") != "takvim":
        return None
    bid = (kart.get("yuk") or {}).get("blok")
    blok = next((b for b in (oku(store, KAYIT, {}) or {}).get("bloklar") or [] if b.get("id") == bid), None)
    if blok is None or blok.get("durum") != "golge":
        return None
    if kart.get("durum") == "reddedildi":
        _blok_durum(store, bid, durum="reddedildi")
        return {"durum": "reddedildi"}
    if kart.get("durum") != "onaylandi":
        return None
    jeton = _erisim(store)
    bas = datetime.fromisoformat(blok["bas"])
    bit = bas + timedelta(minutes=int(blok["dakika"]))
    if _dolu(jeton, bas, bit):  # taken since the proposal: never moved silently, a new card asks again
        g0, g1 = bas.replace(hour=int(GUN[0][:2]), minute=0), bas.replace(hour=int(GUN[1][:2]), minute=0)
        yeni = bos_aralik(_dolu(jeton, g0, g1) + _kendi(store), g0, g1, int(blok["dakika"]))
        nxt = None if yeni is None else _golge(store, blok["baslik"], int(blok["dakika"]), yeni, blok.get("proje"))
        _blok_durum(store, bid, durum="cakisti")  # last: whoever sees "cakisti" also sees the new proposal
        return {"durum": "cakisti", "yeni": nxt}
    tid = _takvim(store, jeton)
    ev = drive._istek(
        f"{API['api']}/calendars/{quote(tid)}/events",
        jeton=jeton,
        govde={"summary": blok["baslik"], "description": m("takvim_aciklama"),
               "start": {"dateTime": bas.isoformat()}, "end": {"dateTime": bit.isoformat()}},
    )  # fmt: skip
    _blok_durum(store, bid, durum="yazildi", etkinlik=str(ev.get("id") or ""), link=str(ev.get("htmlLink") or ""))
    return {"durum": "yazildi"}


def _takvim(store: Any, jeton: str) -> str:
    """The id of the Ellipix calendar; made once (calendar.app.created lets us touch only this one)."""
    tid = str((oku(store, KAYIT, {}) or {}).get("takvim") or "")
    if not tid:
        tid = str(drive._istek(API["api"] + "/calendars", jeton=jeton, govde={"summary": TAKVIM_ADI}).get("id") or "")
        if not tid:
            raise Hata("PROVIDER_ERROR", "Google did not make the calendar.", status=502)
        degistir(store, KAYIT, {}, lambda d: d.update(takvim=tid))
    return tid


def _blok_durum(store: Any, bid: str, **alan: Any) -> None:
    def fn(d: dict[str, Any]) -> None:
        for b in d.get("bloklar") or []:
            if b.get("id") == bid:
                b.update(alan, guncelleme=zaman())

    degistir(store, KAYIT, {}, fn)


DURUM = "/api/v2/takvim-google/durum"  # GET (ADR 0002: the paths live here, server.py wires them)
ROUTES = {"/api/v2/takvim-google/bagla": bagla, "/api/v2/takvim-google/kaldir": kaldir,
          "/api/v2/takvim-google/oner": oner}  # fmt: skip
