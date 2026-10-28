"""Red lines of the desk, the same in both modes (local FileStore, cloud PgStore).

1. Only a human decides: approvals, job proposals, clean-up decisions, answers to questions and closing an
   owner ("sen") step. An agent gets RuleError("insan_karari", 403).
2. An owner step opened by an agent needs a How-do-I box (rehber): RuleError("rehber", 422).
3. At most WIP_LIMIT proposal projects run at once; the next queued one starts by itself.
4. No delete path exists (there is no delete call in the store either).
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from pano_core.kimlik import is_human

WIP_LIMIT = 3
HUMAN_ONLY_PATHS = {
    "/api/v2/onay",
    "/api/oneri",
    "/api/temizlik",
    "/api/v2/geri-al",
    "/api/v2/geri-yukle",
    "/api/v2/guncelleme",  # installing a new version is the person's call
    "/api/v2/ilk-deneyim",
}


class RuleError(Exception):
    def __init__(self, code: str, status: int, detail: str = "") -> None:
        super().__init__(code)
        self.code, self.status, self.detail = code, status, detail


def human_only(
    actor: dict[str, Any], path: str, req: dict[str, Any], projects: list[dict[str, Any]] | None = None
) -> None:
    """Raise when an agent tries to take a decision that belongs to the human."""
    if is_human(actor):
        return
    decides = path in HUMAN_ONLY_PATHS
    if path == "/api/kaydet" and req.get("liste") == "sorular" and "cevap" in (req.get("alanlar") or {}):
        decides = True
    if path == "/api/adim" and not req.get("yeni") and not req.get("not"):
        if req.get("cevap") is not None:
            decides = True
        else:
            p = next((x for x in projects or [] if x.get("id") == req.get("id")), None)
            step = next((a for a in (p or {}).get("adimlar") or [] if a.get("id") == req.get("adim")), None)
            decides = bool(step and step.get("kim") == "sen")
    if decides:
        raise RuleError("insan_karari", 403)


def guide(box: Any) -> dict[str, Any]:
    """How-do-I box: nasil (2-5 lines), cikti, sure, zorluk, yer ('-' if none). str (JSON) or dict."""
    if isinstance(box, str):
        try:
            box = json.loads(box)
        except ValueError:
            raise RuleError("rehber", 422, "json") from None
    if not isinstance(box, dict):
        raise RuleError("rehber", 422, "missing")
    how = box.get("nasil") or []
    if isinstance(how, str):
        how = how.split("|")
    how = [str(x).strip()[:200] for x in how if str(x).strip()]
    fields = {k: str(box.get(k, "") or "").strip()[:300] for k in ("cikti", "sure", "zorluk", "yer")}
    missing = [] if 2 <= len(how) <= 5 else ["nasil"]
    missing += [k for k in ("cikti", "sure", "zorluk") if len(fields[k]) < 2]
    if missing:
        raise RuleError("rehber", 422, ",".join(missing))
    return {"nasil": how, **fields, "yer": fields["yer"] or "-"}


def queued(projects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    waiting = [p for p in projects if p.get("durum") == "sirada"]
    return sorted(waiting, key=lambda p: (p.get("sira", 999), p.get("baslangic", "")))


def pull_queue(projects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    active = [p for p in projects if p.get("durum") == "yapiliyor" and str(p.get("kaynak", "")).startswith("oneri:")]
    line = [p for p in queued(projects) if not p.get("bekletme")]
    started = []
    while len(active) < WIP_LIMIT and line:
        s = line.pop(0)
        s.update(durum="yapiliyor", siradan_cikti=datetime.now().isoformat(timespec="seconds"))
        active.append(s)
        started.append(s)
    return started
