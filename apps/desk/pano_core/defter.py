"""Change ledger: every write leaves one line (who / what / why)."""

from __future__ import annotations

from datetime import datetime
from typing import Any


def who(actor: dict[str, Any]) -> str:
    return "sen \u00b7 Ellipix" if actor.get("kind") == "human" else f"ajan:{actor.get('id', 'ajan')} \u00b7 Ellipix"


def record(
    actor: dict[str, Any], collection: str, item: dict[str, Any], what: str, why: str = "", old: Any = "", new: Any = ""
) -> dict[str, Any]:
    return {
        "zaman": datetime.now().isoformat(timespec="seconds"),
        "kim": who(actor),
        "liste": collection,
        "id": str(item.get("id", ""))[:60],
        "ad": str(item.get("ad") or item.get("baslik") or "")[:120],
        "ne": what,
        "eski": str(old or "")[:200],
        "yeni": str(new or "")[:200],
        "neden": why,
    }


def write(
    store: Any, actor: dict[str, Any], collection: str, item: dict[str, Any], what: str, why: str = "", **ek: Any
) -> None:
    store.olay(record(actor, collection, item, what, why, ek.get("old", ""), ek.get("new", "")))
