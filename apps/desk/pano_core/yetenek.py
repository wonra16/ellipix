"""GET /api/v2/yetenek: what this site can do, so the face hides a button and says why (plan B2).

{"kip": "yerel" | "bulut", "site": kind, "ozellikler": [...], "kapali": {feature: message_key}, "hesap": null}
"""

from __future__ import annotations

from typing import Any

FEATURES = (
    "projeler",
    "onay",
    "not",
    "tuval",
    "radar_okuma",
    "bilgi",
    "icerik",
    "ses",
    "medya",
    "ajan_uyandirma",
    "rutin",
    "telegram",
    "model",
    "klasor_ac",
    "lisans",
    "yazma",
)
OFF_IN_COPY = {
    "ajan_uyandirma": "w_uygula",
    "rutin": "w_duzen",
    "telegram": "w_kural",
    "model": "w_plan",
    "klasor_ac": "w_klasor",
    "lisans": "w_lisans",
}


def capabilities(site: str, live: bool, media: bool, sounds: bool) -> dict[str, Any]:
    off = dict(OFF_IN_COPY)
    if (
        site in ("yerel", "local") and not live
    ):  # own install: agent requests go to the inbox, folders open (server TO_AGENT)
        off.pop("ajan_uyandirma", None)
        off.pop("klasor_ac", None)
        off.pop("rutin", None)  # Radar > Routines run on the person's own desk (server w_routine, yerel/routines.py)
    if live:
        off["yazma"] = "salt_okunur"
    if not media:
        off["medya"] = "medya_yok"
    if not sounds:
        off["ses"] = "ses_yok"
    return {
        "kip": "yerel",
        "site": site,
        "ozellikler": [f for f in FEATURES if f not in off],
        "kapali": off,
        "hesap": None,
    }
