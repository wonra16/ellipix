"""Feature flags (BDA T2, #315/#316): every new canvas ability ships behind a flag, off until the person turns it on
in Settings > Experimental. A kill list can switch a flag off for everyone (ROTA_BAYRAK_KAPAT, comma list, set by the
update channel), whatever the person chose. Flags only show or hide abilities; they never bypass a safety rule.

GET  /api/v2/bayraklar                -> {"bayraklar": [{ad, acik, tr, en, dalga}], "kapatilan": [...]}
POST /api/v2/bayraklar {ad, acik}     -> the same list after the change (a person only)
"""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import Any

ROUTE = "/api/v2/bayraklar"
Read = Callable[[str, Any], Any]
Write = Callable[[str, Any], Any]

# name -> (wave, Turkish, English). Wave 1 = T1-T4, wave 2 = T5-T8 (BDA-YAPIM-PLANI \u00a71, CUMARTESI \u00a72A).
FLAGS: dict[str, tuple[int, str, str]] = {
    "loro_belge": (
        1,
        "Tuval belgesi Loro ile (deneme): geri sarma ve birle\u015ftirme",
        "Canvas document on Loro (trial): rewind and merge",
    ),
    "hayalet_kart": (
        1,
        "Hayalet kartlar: ajan plan\u0131 tuvalde \u00f6nerir, sen Uygula / D\u00fczelt / Vazge\u00e7",
        "Ghost cards: the agent proposes on the canvas; you apply, fix or drop",
    ),
    "prova": (
        1,
        "Prova: b\u00fcy\u00fck i\u015ften \u00f6nce k\u0131sa hali tuvalde",
        "Preview: the short version of a big job first",
    ),
    "cerceve_baglam": (
        1,
        "\u00c7er\u00e7eve = ba\u011flam: ajan yaln\u0131z \u00e7er\u00e7evenin i\u00e7ini g\u00f6r\u00fcr",
        "Frame = context: the agent sees only what you framed",
    ),
    "gorsel_isaret": (
        2,
        "G\u00f6rsel \u00fcst\u00fcne i\u015faret: daire \u00e7iz, not yaz",
        "Mark on an image: circle it, add a note",
    ),
    "kaynak_karti": (
        2,
        "Kaynak kart\u0131: dosya yerinde kal\u0131r, \u00f6nizleme tuvalde",
        "Source card: the file stays where it is, preview on the canvas",
    ),
    "ide_kopru": (
        2,
        "IDE k\u00f6pr\u00fcs\u00fc: her ara\u00e7 sonucunda \u201ctuvalde a\u00e7\u201d",
        "IDE bridge: \u201copen on canvas\u201d after every tool result",
    ),
    "ajan_hali": (
        2,
        "Ajan hali maskotla: d\u00fc\u015f\u00fcn\u00fcyor, tak\u0131ld\u0131, emin de\u011fil",
        "Agent mood on the mascot: thinking, stuck, unsure",
    ),
    "paperclip_kopru": (
        2,
        "Paperclip k\u00f6pr\u00fcs\u00fc (#333): Paperclip ajanlar\u0131 Ellipix'e i\u015f verir",
        "Paperclip bridge (#333): Paperclip agents hand work to Ellipix",
    ),
}


def killed() -> set[str]:
    return {x.strip() for x in os.environ.get("ROTA_BAYRAK_KAPAT", "").split(",") if x.strip()}


def state(read: Read) -> dict[str, bool]:
    saved = ((read("ayarlar_v2", {}) or {}).get("bayraklar") or {}) if read else {}
    off = killed()
    return {k: bool(saved.get(k)) and k not in off for k in FLAGS}


def on(read: Read, name: str) -> bool:
    return state(read).get(name, False)


def listing(read: Read) -> dict[str, Any]:
    s = state(read)
    return {
        "ok": True,
        "bayraklar": [{"ad": k, "acik": s[k], "dalga": w, "tr": tr, "en": en} for k, (w, tr, en) in FLAGS.items()],
        "kapatilan": sorted(killed() & set(FLAGS)),
    }


def handle(method: str, path: str, req: dict[str, Any], read: Read, write: Write) -> tuple[int, Any] | None:
    if path != ROUTE:
        return None
    if method == "GET":
        return 200, listing(read)
    if method == "POST":
        name = str(req.get("ad") or "")
        if name not in FLAGS:
            return 400, {"ok": False, "hata": "bayrak"}
        if name in killed() and req.get("acik"):
            return 409, {"ok": False, "hata": "kapatildi"}
        settings = read("ayarlar_v2", {}) or {}
        flags = dict(settings.get("bayraklar") or {})
        flags[name] = bool(req.get("acik"))
        settings["bayraklar"] = flags
        write("ayarlar_v2", settings)
        return 200, listing(read)
    return 405, {"ok": False}
