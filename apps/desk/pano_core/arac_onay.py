"""The sealed approval list of agent tools the launcher asks for (DENETIM-25EKI-TUR9 #3; ADR 0002: owns its path).

The list is sealed with the desk's own vault key (pano_core.kasa, OS keychain or a 0600 file outside the agent's
folders). The launcher no longer checks any file: it asks the desk (GET ROUTE, through the MCP resource
rota://arac/onayli), so a list an agent writes or seals with a connection key it read opens nothing.
"""

from __future__ import annotations

import json
from typing import Any

from pano_core import kasa

ROUTE = "/api/v2/arac-onayli"  # GET: the approved prints whose seal checks out (no secret, no text)
APPROVED = "arac-onaylari.json"  # in the platform folder beside the connection keys (packages/connect, Tur 9)


def seal(prints: list[str]) -> str:
    return kasa.muhur("arac-muhur", sorted(str(p) for p in prints))


def sealed_prints(home: Any) -> list[str]:
    """The approved prints whose seal checks out under the vault key; anything else is no approval."""
    try:
        rec = json.loads((home / APPROVED).read_text(encoding="utf-8")) if home is not None else {}
    except (OSError, ValueError):
        rec = {}
    rec = rec if isinstance(rec, dict) else {}
    prints = [str(p) for p in rec.get("onayli") or []]
    return prints if kasa.muhur_dogru("arac-muhur", sorted(prints), rec.get("imza")) else []


def handle(home: Any) -> tuple[int, dict[str, Any]]:
    return 200, {"ok": True, "data": {"onayli": sealed_prints(home)}}
