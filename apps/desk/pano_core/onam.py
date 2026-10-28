"""#227 "okudum, anladim": the person's own consent, box by box, before their agent is connected.

Texts: faz0/hukuk/KAYIT-ONAY-METINLERI.md (v0.1, draft until the expert check). The screen (web/onam.js) shows each
box unticked, one topic per box, TR and EN; this module only keeps what the person ticked:
    onamlar = {<kod>: {kod, surum, zaman, cihaz}}
- K2: outputs are suggestions / my own agent, keys and accounts are mine / the liability line;
- K7: connecting my own agent and key on these terms.
A box counts only at the current text version; when the version changes, only that box is asked again (K12).
Only the person gives consent (an agent never ticks a box). Nothing is ever removed: a new tick replaces the entry
and the old one goes to the entry's "onceki" list.
"""

from __future__ import annotations

from typing import Any

from pano_core.kart import Hata, degistir, insan, oku, zaman, zarf

ONAM = "onamlar"
SURUM = {"K2": "v0.1", "K7": "v0.1"}
BAGLAMA = ("K2", "K7")  # what connecting an agent needs


def eksik(store: Any, kodlar: tuple[str, ...] = BAGLAMA) -> list[str]:
    have = oku(store, ONAM, {}) or {}
    return [k for k in kodlar if (have.get(k) or {}).get("surum") != SURUM[k]]


def durum(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/onam: which boxes are given at the current version, which are still needed to connect."""
    have = oku(store, ONAM, {}) or {}
    return zarf({"surum": SURUM, "verilen": {k: have[k] for k in have if k in SURUM}, "eksik": eksik(store)})


def ver(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/onam {kodlar: [..], surum: {kod: v}, cihaz}: the person ticked these boxes on this text version."""
    if not insan(actor):
        raise Hata("SCOPE_DENIED", "Only the person gives consent.", status=403)
    kodlar = [str(k) for k in (req.get("kodlar") or []) if str(k) in SURUM]
    seen = req.get("surum") if isinstance(req.get("surum"), dict) else {}
    if not kodlar or any(seen.get(k) != SURUM[k] for k in kodlar):
        raise Hata("INVALID_INPUT", "The consent text changed; read it again.", status=409)
    cihaz = str(req.get("cihaz") or "")[:200]

    def put(d: dict[str, Any]) -> None:
        for k in kodlar:
            old = d.get(k)
            d[k] = {"kod": k, "surum": SURUM[k], "zaman": zaman(), "cihaz": cihaz}
            if old:
                d[k]["onceki"] = [*(old.pop("onceki", []) or []), old][-20:]

    degistir(store, ONAM, {}, put)
    return zarf({"eksik": eksik(store)})


ROUTES = {
    ("GET", "/api/v2/onam"): durum,
    ("POST", "/api/v2/onam"): ver,
}
