"""The desk's side of #415 / G-06 (and the licence of #343): what this account holds, and one method step at a time.

- ``haklar()``: the packs the server's signed licence names. The licence (rota_shared.lisans, Ed25519, algorithm fixed
  in code) is fetched from the cloud account this desk is linked to, verified here, and kept in the per-user config
  folder (outside every data folder). It is renewed daily; with no internet it still opens read-only work for 7 more
  days. A licence that does not verify counts nothing, so editing the file opens nothing.
- ``iskelet()``: G-06, the door data of the held packs (questions, stages, gate names, measure, delivery) and the
  capability map, so a shipped desk plans with its packs. Signed by the server like the licence, kept next to it,
  renewed in the background when older than YENILE_SN; a bundle older than the kept one never replaces it; with no
  internet the last good one counts for the licence's 7 offline days. No method text is in it (#415).
- ``adim(ad, n)``: asks the cloud for one step and hands it on unchanged (the text, its marks and its lease never
  touch the disk here).
No cloud link: the free door skills still work; the method steps say they need the account.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
import urllib.parse
from typing import Any

from rota_shared import lisans

from . import cloud_link

YENILE_SN = 6 * 3600  # ask the cloud again after this long (the pass itself lasts a day)


def _file() -> str:
    return os.path.join(cloud_link.config_dir(), "lisans.json")


def _oku() -> dict[str, Any]:
    try:
        with open(_file(), encoding="utf-8") as f:
            v = json.load(f)
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        return {}


def _yaz(v: dict[str, Any]) -> None:
    os.makedirs(cloud_link.config_dir(), exist_ok=True)
    tmp = _file() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(v, f)
    os.replace(tmp, _file())


def _jeton() -> tuple[str, str]:
    v = cloud_link._load()
    return str(v.get("url") or cloud_link.cloud_url()), str(v.get("jeton") or "")


def yenile() -> dict[str, Any] | None:
    """Fetch and verify a fresh licence; None when not linked or not reachable (the kept one still counts)."""
    url, token = _jeton()
    if not token:
        return None
    try:
        code, j = cloud_link._call("GET", url + "/api/v2/yontem/kira", token=token)
    except cloud_link.LinkError:
        return None
    tok = str(((j or {}).get("data") or {}).get("kira") or "") if code == 200 else ""
    try:
        yuk = lisans.dogrula(tok, "lisans")
    except lisans.LisansHata:
        return None
    _yaz({"kira": tok, "alindi": int(time.time())})
    return yuk


def haklar(simdi: float | None = None) -> list[str]:
    t = time.time() if simdi is None else simdi
    rec = _oku()
    if not rec.get("kira") or t - float(rec.get("alindi") or 0) > YENILE_SN:
        fresh = yenile()
        if fresh is not None:
            return list(fresh.get("haklar") or [])
        rec = _oku()
    try:
        return list(lisans.dogrula(str(rec.get("kira") or ""), "lisans", simdi=t, cevrimdisi=True).get("haklar") or [])
    except lisans.LisansHata:
        return []


def _iskelet_file() -> str:
    return os.path.join(cloud_link.config_dir(), "iskelet.json")


_ISKELET_LOCK = threading.Lock()  # one write at a time
_ISKELET_YENILENIYOR = threading.Lock()  # one background refresh at a time
_ISKELET_BELLEK: dict[str, Any] = {}  # {"imza": (mtime_ns, size), "yuk": payload}: verified once per file version


def _iskelet_kayit() -> dict[str, Any]:
    try:
        with open(_iskelet_file(), encoding="utf-8") as f:
            v = json.load(f)
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        return {}


def iskelet_yenile() -> dict[str, Any] | None:
    """Fetch, verify and keep a fresh pack skeleton; None when not linked, not reachable or not newer than the kept."""
    url, token = _jeton()
    if not token:
        return None
    try:
        code, j = cloud_link._call("GET", url + "/api/v2/yontem/iskelet", token=token)
    except cloud_link.LinkError:
        return None
    tok = str(((j or {}).get("data") or {}).get("iskelet") or "") if code == 200 else ""
    try:
        yuk = lisans.dogrula(tok, "iskelet")
    except lisans.LisansHata:
        return None
    with _ISKELET_LOCK:
        eski = _iskelet_kayit()
        try:
            onceki = int(lisans.dogrula(str(eski.get("kira") or ""), "iskelet", cevrimdisi=True)["iat"])
        except lisans.LisansHata:
            onceki = 0
        if int(yuk["iat"]) < onceki:  # a replayed older bundle never rolls the packs back
            return None
        os.makedirs(cloud_link.config_dir(), exist_ok=True)
        tmp = _iskelet_file() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"kira": tok, "alindi": int(time.time()), "surum": yuk.get("surum")}, f)
        os.replace(tmp, _iskelet_file())
    return yuk


def _arkada_yenile() -> None:
    if _ISKELET_YENILENIYOR.acquire(blocking=False):

        def run() -> None:
            try:
                iskelet_yenile()
            finally:
                _ISKELET_YENILENIYOR.release()

        threading.Thread(target=run, daemon=True).start()


def iskelet(simdi: float | None = None, tazele: bool = True) -> dict[str, Any]:
    """{"paketler": {...}, "kartlar": [...]} from the kept, verified bundle ({} when there is none that verifies).
    Never waits on the network: a missing or old bundle is renewed in the background for the next plan."""
    t = time.time() if simdi is None else simdi
    try:
        st = os.stat(_iskelet_file())
        imza: Any = (st.st_mtime_ns, st.st_size)
    except OSError:
        imza = None
    if imza is None:
        _ISKELET_BELLEK.clear()
    elif _ISKELET_BELLEK.get("imza") != imza:
        rec = _iskelet_kayit()
        try:
            yuk = lisans.dogrula(str(rec.get("kira") or ""), "iskelet", simdi=t, cevrimdisi=True)
            _ISKELET_BELLEK.update(imza=imza, yuk=yuk, alindi=float(rec.get("alindi") or 0))
        except lisans.LisansHata:
            _ISKELET_BELLEK.clear()
    yuk = _ISKELET_BELLEK.get("yuk") or {}
    if tazele and (not yuk or t - float(_ISKELET_BELLEK.get("alindi") or 0) > YENILE_SN):
        _arkada_yenile()
    if not yuk or int(yuk.get("cevrimdisi") or 0) <= t:  # past the 7 offline days: nothing counts
        return {}
    return {"paketler": dict(yuk.get("paketler") or {}), "kartlar": list(yuk.get("kartlar") or [])}


AD = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
ROUTES = ("/api/v2/yontem/haklar", "/api/v2/yontem/adim")  # GET (ADR 0002: the paths live here, server.py wires them)


def handle(path: str, q: dict[str, list[str]]) -> tuple[int, dict[str, Any]]:
    if path == ROUTES[0]:
        return 200, {"ok": True, "data": {"haklar": haklar()}}
    n = q.get("adim", ["0"])[0]
    return adim(q.get("ad", [""])[0], int(n) if n.isdigit() else -1)


def adim(ad: str, n: int) -> tuple[int, dict[str, Any]]:
    if not AD.fullmatch(ad) or not 0 <= n < 1000:
        return 404, {"ok": False, "error": {"code": "NOT_FOUND", "message": "No such method step."}}
    url, token = _jeton()
    if not token:
        return 403, {
            "ok": False,
            "error": {
                "code": "SCOPE_DENIED",
                "message": "This method comes from the Ellipix account; link the desk in Settings > Account first.",
            },
        }
    try:
        code, j = cloud_link._call(
            "GET", url + "/api/v2/yontem/adim?" + urllib.parse.urlencode({"ad": ad, "adim": n}), token=token
        )
    except cloud_link.LinkError:
        return 503, {
            "ok": False,
            "error": {
                "code": "PENDING",
                "message": "The method needs the internet; try again when online.",
                "retryable": True,
            },
        }
    return code, j if isinstance(j, dict) else {}
