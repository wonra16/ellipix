"""#457 X5: a post the person shared from the X desk becomes a card in their "X content creator" project.

POST /api/v2/radar/xmasa/paylastim {url, taslak, gun, dil} -> {ok, proje, kart, kartlar, satir}

The person posts on X by hand, then pastes the post's address. The Radar keeps the measure row (apps/radar/xmasa.py:
48 h and 7 d views against the person's own median); this module writes the project and two "did it work" measure
cards (48 h, 7 d; pano_core.olcum, the same cards an approved plan opens) through the store, like radar_proje. The
project is made once (kaynak "xmasa") and reused; the same post again is the same cards. Only the person shares, so
only the person calls this; the words come from the Radar's messages in the page's language.
"""

from __future__ import annotations

import secrets
import time
from collections.abc import Callable
from datetime import date
from typing import Any

from pano_core.olcum import yayin_kartlari

ROUTE = "/api/v2/radar/xmasa/paylastim"


def _project(name: str) -> dict[str, Any]:
    return {
        "id": f"p-{time.strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(2)}",
        "ad": name,
        "amac": name,
        "his": "",
        "durum": "yapiliyor",
        "asama": 1,
        "baslangic": time.strftime("%Y-%m-%d"),
        "olcut": "",
        "raporlar": [],
        "depo": [],
        "notlar": [],
        "adimlar": [],
        "kaynak": "xmasa",
        "paket": "x-icerik-masasi",
        "sonuc": "",
        "sonuc_notu": "",
        "sonuc_tarih": "",
    }


def handle(
    path: str,
    req: dict[str, Any],
    read: Callable[[str, Any], Any],
    write: Callable[[str, Any], None],
    actor: dict[str, Any],
    record: Callable[[dict[str, Any]], dict[str, Any]],
) -> tuple[int, dict[str, Any]] | None:
    if path != ROUTE:
        return None
    if actor.get("kind") == "agent":  # sharing is the person's act; an agent never reports a post as shared
        return 403, {"ok": False, "hata": "insan"}
    try:
        got = record(req)
    except PermissionError as e:
        return 200, {"ok": False, "kapali": True, "hata": str(e)}
    except ValueError as e:
        return 400, {"ok": False, "hata": str(e)}
    row, words = got["satir"], got["metin"]
    projects = list(read("projeler", []) or [])
    project = next(
        (p for p in projects if isinstance(p, dict) and p.get("kaynak") == "xmasa" and p.get("durum") != "arsiv"), None
    )
    if project is None:
        project = _project(words["proje"])
        write("projeler", [*projects, project])
    cards = list(read("kartlar", []) or [])
    key = f"xmasa:{row['id']}"
    old = next((k for k in cards if isinstance(k, dict) and k.get("kaynak") == key), None)
    if old:
        return 200, {"ok": True, "proje": project["id"], "kart": old["id"], "satir": row, "zaten": True}
    # Kol 1's "did it work" cards (pano_core.olcum), one per window; the post is out, so its link starts the windows
    # today (t14-denetim: windows start at publish/delivery). kaynak "xmasa:<post id>" keeps one set per post.
    # the windows start on the day the post went up on X when the collection saw it, else today (pasted now)
    bas = date.fromisoformat(str(row["x_zaman"])[:10]) if row.get("x_zaman") else None
    olcut = {"48sa": words["o48"], "7g": words["o7"]}
    yeni = yayin_kartlari(project["id"], words["kart"], row["url"], olcut, key, bas)
    write("kartlar", [*cards, *yeni])
    card = yeni[0]
    return 200, {
        "ok": True,
        "proje": project["id"],
        "kart": card["id"],
        "kartlar": [c["id"] for c in yeni],
        "satir": row,
    }
