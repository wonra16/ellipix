"""Monthly credit estimate for the chosen sources (RADAR-KAYNAK section 3.1). 1 credit = $0.0005 of our cost.

Free paths (RSS, open APIs, the browser extension, your own agent or local model) never count against credits; the
"kredi_degeri" column is only our cost in credit terms (for the cloud plan), not a charge. Paid sources (X API
counts, xAI search, YouTube keyword search) would be charged and are shown before they are added; this local
Radar has none of them switched on. Numbers are estimates [T] to be measured in the first month.
Ellipix sells no credits (#345, #391): "credit" here is only an internal cost unit. The paid X API rows are closed
(#372-B20): a source of a closed kind is counted under "kapali", never as a paid source.
"""

from __future__ import annotations

from typing import Any

# kind -> (free?, credit value per source per month)
UNIT = {
    "rss": (True, 5),
    "youtube": (True, 5),
    "github": (True, 5),
    "reddit": (True, 5),
    "haber": (True, 60),
    "x_oturum": (True, 0),
    "x_api": (False, 1500),  # closed, #372-B20
    "x_sayim": (False, 300),  # closed, #372-B20
    "youtube_arama": (False, 30),
    "xai_arama": (False, 150),
}
CLOSED = {"x_api": "closed, #372-B20", "x_sayim": "closed, #372-B20"}


def estimate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    active = [r for r in rows if r.get("durum", "aktif") == "aktif"]
    closed = [r for r in active if str(r.get("tur")) in CLOSED]
    active = [r for r in active if str(r.get("tur")) not in CLOSED]
    free = [r for r in active if UNIT.get(str(r.get("tur")), (True, 5))[0]]
    paid = [r for r in active if not UNIT.get(str(r.get("tur")), (True, 5))[0]]
    return {
        "ucretsiz": len(free),
        "kredili": len(paid),
        "aylik_kredi": sum(UNIT[str(r["tur"])][1] for r in paid),
        "kredi_degeri": sum(UNIT.get(str(r.get("tur")), (True, 5))[1] for r in free),
        "kapali": len(closed),
    }
