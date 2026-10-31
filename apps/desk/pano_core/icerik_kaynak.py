"""#509: a Radar finding or an X desk post becomes a content job (RADAR lane, tur 31).

idea_row: "Make content" leaves three idea cards under Content at once. They are fixed angles made by code, and say so;
nobody has to be connected for them, and the source's facts are never made up.
open_project: POST /api/v2/radar/content-project {kaynak, fikir?, dil} -> a project with the source attached, and the
video plan's questions (the same start as the New job page). Only the person opens a job this way.

The source's words come from a web page or a stranger's post: they stay in a "kaynaktan" note, which an agent reads as
untrusted_text (kart.baglam). A post's text never enters the plan's sentence. Nothing here publishes anything.
"""

from __future__ import annotations

import re
import secrets
import time
from typing import Any

from pano_core.asistan import istek
from pano_core.kart import degistir, insan_sart, oku, zarf

ROUTE = "/api/v2/radar/content-project"
TURLER = ("radar", "x")

ACILAR: dict[str, list[dict[str, str]]] = {
    "tr": [
        {"tur": "G\u00f6steri", "baslik": "Yap\u0131p g\u00f6ster",
         "anlatim": "Konuyu anlatma, \u00e7al\u0131\u015f\u0131rken g\u00f6ster: sonu\u00e7la a\u00e7, sonra "
                    "nas\u0131l oldu\u011funu g\u00f6ster."},
        {"tur": "K\u0131yas", "baslik": "\u00d6nce ve sonra",
         "anlatim": "\u0130ki hali yan yana koy; fark tek bak\u0131\u015fta anla\u015f\u0131ls\u0131n."},
        {"tur": "Soru", "baslik": "Tek soruyla a\u00e7",
         "anlatim": "\u0130zleyicinin akl\u0131ndaki soruyla ba\u015fla, cevab\u0131 kaynaktaki bilgiyle ver."},
    ],
    "en": [
        {"tur": "Demo", "baslik": "Show it working",
         "anlatim": "Do not explain the topic, show it running: open with the result, then how it came about."},
        {"tur": "Compare", "baslik": "Before and after",
         "anlatim": "Put the two states side by side so the difference reads at a glance."},
        {"tur": "Question", "baslik": "Open with one question",
         "anlatim": "Start with the question the viewer already has, answer it with what the source says."},
    ],
}  # fmt: skip
CUMLE = {
    "tr": {
        "radar": "K\u0131sa dikey video i\u00e7eri\u011fi ({aci}): {ad}",
        "x": "X g\u00f6nderisinden k\u0131sa dikey video i\u00e7eri\u011fi ({aci}): {ad}",
    },
    "en": {"radar": "Short vertical video ({aci}): {ad}", "x": "Short vertical video from an X post ({aci}): {ad}"},
}  # fmt: skip


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _url(v: Any) -> str:
    u = str(v or "").strip()[:500]
    return u if re.match(r"https?://", u, re.I) else ""  # goes into a link on the page


def _tek_satir(v: Any, n: int) -> str:
    return " ".join(str(v or "").split())[:n]


def idea_row(bulgu: dict[str, Any], not_: str, dil: str) -> dict[str, Any]:
    """One row for the Content > Ideas tab (hizli_tarama, mod "icerik"), already done: the angles need no one."""
    ad = _tek_satir(bulgu.get("tr_baslik") or bulgu.get("baslik") or bulgu.get("url"), 200) or "Radar"
    url = _url(bulgu.get("url"))
    return {
        "id": f"if-{secrets.token_hex(4)}",
        "tarih": _stamp(),
        "mod": "icerik",
        "durum": "bitti",
        "metin": ad,
        "kaynak_id": _tek_satir(bulgu.get("id") or ad, 80),
        "not": str(not_ or "")[:500],
        "kaynak_bulgu": {
            "baslik": ad,
            "url": url,
            "neden": str(bulgu.get("neden") or "")[:1200],
            "ozet": str(bulgu.get("ozet") or "")[:1200],
        },
        "fikir": {
            "konu": ad,
            "acilar": True,  # fixed angles made by code; the page says so
            "fikirler": ACILAR["en" if dil == "en" else "tr"],
            "kaynaklar": [url] if url else [],
        },
    }


def add_idea(rows: list[Any], row: dict[str, Any]) -> dict[str, Any]:
    """The same finding again is the same cards, in place."""
    for old in rows:
        if isinstance(old, dict) and old.get("mod") == "icerik" and old.get("kaynak_id") == row["kaynak_id"]:
            return old
    rows.append(row)
    return row


def _project_for(store: Any, key: str) -> dict[str, Any] | None:
    rows = oku(store, "projeler", []) or []
    return next((p for p in rows if isinstance(p, dict) and p.get("kaynak") == key and p.get("durum") != "arsiv"), None)


def open_project(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    insan_sart(actor, "open a content job")
    k = req.get("kaynak") if isinstance(req.get("kaynak"), dict) else {}
    tur = k.get("tur") if k.get("tur") in TURLER else "radar"
    sid = _tek_satir(k.get("id") or k.get("url") or k.get("baslik"), 80)
    dil = "en" if req.get("dil") == "en" else "tr"
    url = _url(k.get("url"))
    key = f"icerik:{tur}:{sid}"
    old = _project_for(store, key)
    if old:  # a second click or another tab: the project and plan it already became
        plans = [p for p in oku(store, "planlar", []) or [] if isinstance(p, dict) and p.get("proje") == old["id"]]
        if plans:
            return zarf({"proje": old["id"], "plan": plans[-1]["id"], "zaten": True})
    handle = re.sub(r"[^A-Za-z0-9_]", "", str(k.get("handle") or ""))[:30]
    # a post's text is a stranger's words: its name in the plan is the account, a finding's is the Radar's own title
    ad = f"@{handle}" if tur == "x" and handle else _tek_satir(k.get("baslik"), 90) or url or sid or "Radar"
    fikir = req.get("fikir") if isinstance(req.get("fikir"), dict) else {}
    aci = _tek_satir(fikir.get("baslik"), 60) or ACILAR[dil][0]["baslik"]
    pid = old["id"] if old else f"p-{time.strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(2)}"
    if not old:
        project = {
            "id": pid, "ad": ad, "amac": ad, "his": "", "durum": "fikir", "asama": 1, "baslangic": _stamp()[:10],
            "olcut": "", "raporlar": [], "depo": [], "notlar": [], "adimlar": [], "kaynak": key,
            "kaynak_kart": {"tur": tur, "ad": ad, "url": url},
            "sonuc": "", "sonuc_notu": "", "sonuc_tarih": "",
        }  # fmt: skip
        said = "\n".join(x for x in (ad, str(k.get("metin") or "")[:2500], url) if x)
        note = {
            "id": f"nt_{secrets.token_hex(4)}", "ref": pid, "metin": said[:4000], "gizli": False, "kim": "radar",
            "kaynak": f"kaynaktan:{tur}:{sid}", "tarih": _stamp(),
        }  # fmt: skip
        degistir(store, "projeler", [], lambda L: L.append(project))
        degistir(store, "notlar", [], lambda L: L.append(note))
    sentence = CUMLE[dil][tur].format(aci=aci, ad=ad)
    out = istek(store, actor, {"metin": sentence, "page": True, "dil": dil, "tur": "video", "proje": pid, "link": url})[
        "data"
    ]
    return zarf({"proje": pid, "plan": out["plan"]["id"], "brain": out["brain"]})


ROUTES = {("POST", ROUTE): open_project}
