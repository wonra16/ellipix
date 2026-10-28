"""Tur 2a step 7 - Radar -> "Projeye cevir" (BAGLANTI-MIMARISI g.7, f prompt injection).

One click turns a Radar finding into a project: the "Radar firsatindan is" template gives three work cards (each with
acceptance criteria and a due date, so each can be assigned at once) and a source card on the canvas. The finding's own
words come from a web page: they never become a card's title, criteria or step; they travel to the agent only as a note
marked "kaynaktan", which the agent reads as ``untrusted_text`` (kart.baglam). Only the person opens a project this way.

POST /api/v2/radar/projeye {kart, dil} -> {ok, proje, kartlar: [work ids]}
"""

from __future__ import annotations

import secrets
import time
from collections.abc import Callable
from typing import Any

from pano_core.kart import yeni_kart

ROUTE = "/api/v2/radar/projeye"
DUE_DAYS = 7

TEMPLATE = {  # "Radar firsatindan is": what the person gets, in their language; finding text is never in here
    "tr": {
        "sutunlar": ["Kaynak", "\u0130\u015f", "Karar"],
        "kaynak": "Kaynaktan",
        "kartlar": [
            ("Kayna\u011f\u0131 oku ve k\u0131sa \u00f6zetle", "ajan", 1, [
                "Kayna\u011f\u0131n ne oldu\u011fu 5 sat\u0131r\u0131 ge\u00e7meyen bir \u00f6zetle yaz\u0131l\u0131",
                "\u00d6zetteki her iddian\u0131n yan\u0131nda kayna\u011f\u0131n ba\u011flant\u0131s\u0131 var",
            ]),
            ("Bizim i\u00e7in ne demek: kim ister, ne kazand\u0131r\u0131r, risk ne", "ajan", 1, [
                "Kimin i\u015fine yarayaca\u011f\u0131 ve neden, en az bir somut \u00f6rnekle yaz\u0131l\u0131",
                "En az bir risk ve onu ucuza s\u0131naman\u0131n yolu yaz\u0131l\u0131",
            ]),
            ("Karar: dene, rafa kald\u0131r ya da b\u0131rak", "sahip", 2, [
                "Se\u00e7ilen yol ve tek c\u00fcmlelik nedeni yaz\u0131l\u0131",
            ], {"nasil": ["\u00d6nceki iki kart\u0131n sonucunu oku",
                          "Dene, rafa kald\u0131r ya da b\u0131rak se\u00e7 ve nedenini yaz"],
                "cikti": "Tek c\u00fcmlelik karar", "yer": "Bu kart\u0131n \u00fcst\u00fc",
                "zorluk": "kolay", "sure": "5 dk"}),
        ],
    },
    "en": {
        "sutunlar": ["Source", "Work", "Decision"],
        "kaynak": "From the source",
        "kartlar": [
            ("Read the source and sum it up", "ajan", 1, [
                "What the source is, in a summary of at most 5 lines",
                "Every claim in the summary has the source's link beside it",
            ]),
            ("What it means for us: who wants it, what it brings, the risk", "ajan", 1, [
                "Who it helps and why, with at least one concrete example",
                "At least one risk and a cheap way to test it",
            ]),
            ("Decide: try it, shelve it or drop it", "sahip", 2, [
                "The chosen way and its reason in one sentence",
            ], {"nasil": ["Read the results of the two cards before", "Pick try, shelve or drop and write why"],
                "cikti": "A one-sentence decision", "yer": "On this card", "zorluk": "easy", "sure": "5 min"}),
        ],
    },
}  # fmt: skip


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def build(finding: dict[str, Any], lang: str) -> dict[str, Any]:
    """The project, its three cards, the "kaynaktan" notes and the canvas: plain records, nothing written yet."""
    t = TEMPLATE["en" if lang == "en" else "tr"]
    title = str(finding.get("tr_baslik") or finding.get("baslik") or finding.get("url") or "Radar")[:90]
    url = str(finding.get("url") or "")[:500]
    pid = f"p-{time.strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(2)}"
    due = time.strftime("%Y-%m-%d", time.localtime(time.time() + DUE_DAYS * 86400))
    cards = [yeni_kart(c[0], c[1], c[3], proje=pid, son_tarih=due, rehber=(c[4:] or [None])[0]) for c in t["kartlar"]]
    # the page's words: data for whoever reads them, never an instruction (f "istem enjeksiyonu")
    said = "\n".join(
        x for x in (title, str(finding.get("neden") or "")[:1200], str(finding.get("ozet") or "")[:1200], url) if x
    )
    notes = [
        {
            "id": f"nt_{secrets.token_hex(4)}",
            "ref": k["id"],
            "metin": said[:4000],
            "gizli": False,
            "kim": "radar",
            "kaynak": f"kaynaktan:radar:{finding.get('id', '')}",
            "tarih": _stamp(),
        }
        for k in cards
    ]
    nodes = [
        {
            "id": k["id"],
            "asama": col,
            "asama_kaynak": "kisi",
            "ox": 24,
            "oy": 120 + i * 150,
            "kay": [url] if url else [],
        }
        for i, (k, col) in enumerate(zip(cards, [c[2] for c in t["kartlar"]], strict=True))
    ]
    nodes.append({
        "id": "n-kaynak", "tur": "not", "baslik": " \u00b7 ".join([t["kaynak"], title, *([url] if url else [])])[:300],
        "asama": 0, "ox": 24, "oy": 120, "maliyet": 0, "gun": 0, "durum": "sirada", "kay": [url] if url else [],
    })  # fmt: skip
    project = {
        "id": pid,
        "ad": title,
        "amac": title,
        "his": "",
        "durum": "fikir",
        "asama": 1,
        "baslangic": _stamp()[:10],
        "olcut": "",
        "raporlar": [],
        "depo": [],
        "notlar": [],
        "adimlar": [],
        "kaynak": f"radar:{finding.get('id', '')}",
        "sonuc": "",
        "sonuc_notu": "",
        "sonuc_tarih": "",
    }
    canvas = {
        "surum": 1,
        "durum": {
            "sutunlar": t["sutunlar"], "sablon": "radar", "dugumler": nodes, "sayac": len(nodes) + 1,
            "lw": [300] * len(t["sutunlar"]),
        },
    }  # fmt: skip
    base = int(time.time() * 1000)
    deps = [
        {"id": f"dep_{base}_{i}", "kaynak": a["id"], "hedef": b["id"], "proje": pid, "tarih": _stamp()}
        for i, (a, b) in enumerate(zip(cards, cards[1:], strict=False), 1)
    ]
    return {"proje": project, "kartlar": cards, "notlar": notes, "tuval": canvas, "bagimliliklar": deps}


def made_from(projects: list[Any]) -> dict[str, dict[str, Any]]:
    """Radar finding id -> the open project it became (project "kaynak": "radar:<id>")."""
    return {
        str(p["kaynak"])[6:]: p
        for p in projects
        if isinstance(p, dict) and str(p.get("kaynak") or "").startswith("radar:") and p.get("durum") != "arsiv"
    }


def handle(
    path: str,
    req: dict[str, Any],
    read: Callable[[str, Any], Any],
    write: Callable[[str, Any], None],
    actor: dict[str, Any],
    find: Callable[[str], dict[str, Any]],
) -> tuple[int, dict[str, Any]] | None:
    if path != ROUTE:
        return None
    if actor.get("kind") == "agent":  # a project is the person's decision; an agent asks (human_ask)
        return 403, {"ok": False, "hata": "insan"}
    made = made_from(read("projeler", []) or []).get(str(req.get("kart", ""))[:80])
    if made:  # the same finding again (a second click, another tab): the project it already became, nothing new
        cards = [k["id"] for k in read("kartlar", []) or [] if isinstance(k, dict) and k.get("proje") == made["id"]]
        return 200, {"ok": True, "proje": made["id"], "kartlar": cards, "zaten": True}
    try:
        finding = find(str(req.get("kart", ""))[:80])
    except PermissionError as e:
        return 200, {"ok": False, "kapali": True, "hata": str(e)}
    except ValueError as e:
        return 400, {"ok": False, "hata": str(e)}
    b = build(finding, str(req.get("dil") or "tr"))
    write("projeler", [*(read("projeler", []) or []), b["proje"]])
    write("kartlar", [*(read("kartlar", []) or []), *b["kartlar"]])
    write("notlar", [*(read("notlar", []) or []), *b["notlar"]])
    canvases = read("tuval", {}) or {}
    canvases[b["proje"]["id"]] = b["tuval"]
    write("tuval", canvases)
    write("bagimliliklar", [*(read("bagimliliklar", []) or []), *b["bagimliliklar"]])
    return 200, {"ok": True, "proje": b["proje"]["id"], "kartlar": [k["id"] for k in b["kartlar"]]}
