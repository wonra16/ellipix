"""Rule engine for "My rules" (WS-4 screen, WS-1 rules, WS-2 / WS-5 call sites).

Rules live in ``ayarlar_v2.kurallar = {profil, kapali: [...], liste: [rule]}``; a rule has ``tur`` (izin/tercih),
``eylem`` (harcama/kelime/bildirim/model/serbest), ``kosul``, ``uygulama`` (kod/metin), ``durum`` (acik/gozlem/arsiv).

Split (decision 22 Oct): this module only *decides* (pure functions, no I/O, no model call):
- ``spend(...)``      WS-2 dispatch asks before holding the day cap        -> allowed / reason / observed
- ``quiet(...)``      WS-5 notifications ask before sending                 -> hold or send (urgent always sends)
- ``instructions()``  WS-2 serves it as ``rota://rules/effective``          -> plain lines for every agent
- ``model_sirasi()``  the model picker (ajanlar.sec)                      -> ucuz / iyi / ''
``gozlem`` rules never block; they are returned as "would have applied" so the caller logs them for 7 days.
The strictest limit wins (profile and rules together). The 8 core protections stay in code elsewhere.
"""

from __future__ import annotations

from datetime import datetime, time
from typing import Any

from pano_core import bildirim


def _rules(settings: dict[str, Any], state: str) -> list[dict[str, Any]]:
    block = settings.get("kurallar") or {}
    return [r for r in block.get("liste") or [] if isinstance(r, dict) and r.get("durum", "acik") == state]


def _limits(rules: list[dict[str, Any]], profile: dict[str, Any] | None) -> dict[str, int | None]:
    once = [
        int(r["kosul"]["tek_sefer_en_cok"])
        for r in rules
        if r.get("eylem") == "harcama" and (r.get("kosul") or {}).get("tek_sefer_en_cok") is not None
    ]
    daily = [
        int(r["kosul"]["gunluk_toplam_en_cok"])
        for r in rules
        if r.get("eylem") == "harcama" and (r.get("kosul") or {}).get("gunluk_toplam_en_cok") is not None
    ]
    p = (profile or {}).get("harcama") or {}
    if p.get("tek_sefer_en_cok") is not None:
        once.append(int(p["tek_sefer_en_cok"]))
    if p.get("gunluk_toplam_en_cok") is not None:
        daily.append(int(p["gunluk_toplam_en_cok"]))
    return {"tek_sefer_en_cok": min(once) if once else None, "gunluk_toplam_en_cok": min(daily) if daily else None}


def spend_limits(settings: dict[str, Any], profile: dict[str, Any] | None = None) -> dict[str, int | None]:
    """Strictest per-spend and per-day limit in TRY (None = no rule)."""
    return _limits(_rules(settings, "acik"), profile)


def spend(
    settings: dict[str, Any], amount_try: float, spent_today_try: float, profile: dict[str, Any] | None = None
) -> dict[str, Any]:
    """May this spend go ahead? amount and today's total in TRY."""
    lim = spend_limits(settings, profile)
    reason = ""
    if lim["tek_sefer_en_cok"] is not None and amount_try > lim["tek_sefer_en_cok"]:
        reason = "tek_sefer"
    elif lim["gunluk_toplam_en_cok"] is not None and spent_today_try + amount_try > lim["gunluk_toplam_en_cok"]:
        reason = "gunluk"
    seen = _limits(_rules(settings, "gozlem"), None)
    observed = []
    if seen["tek_sefer_en_cok"] is not None and amount_try > seen["tek_sefer_en_cok"]:
        observed.append("tek_sefer")
    if seen["gunluk_toplam_en_cok"] is not None and spent_today_try + amount_try > seen["gunluk_toplam_en_cok"]:
        observed.append("gunluk")
    return {"izin": not reason, "neden": reason, "limit": lim, "gozlem": observed}


def _hm(text: str, default: str) -> time:
    try:
        return datetime.strptime(str(text or default), "%H:%M").time()
    except ValueError:
        return datetime.strptime(default, "%H:%M").time()


def quiet(settings: dict[str, Any], when: datetime, urgent: bool = False) -> dict[str, Any]:
    """Hold a notification during quiet hours (a range may cross midnight); urgent ones always go."""
    for r in _rules(settings, "acik"):
        if r.get("eylem") != "bildirim":
            continue
        k = r.get("kosul") or {}
        start, end = _hm(k.get("sessiz_baslangic"), "23:00"), _hm(k.get("sessiz_bitis"), "08:00")
        inside = bildirim.in_quiet({"quiet": [start.strftime("%H:%M"), end.strftime("%H:%M")]}, when)  # one rule
        if inside and not urgent:
            return {"gonder": False, "neden": "sessiz_saat", "bitis": end.strftime("%H:%M")}
    return {"gonder": True, "neden": "acil" if urgent else ""}


def model_sirasi(settings: dict[str, Any]) -> str:
    """The person's own model rule: "ucuz" (cheap model first), "iyi" (best model first) or "" (the care level
    decides). The newest open rule wins; ajanlar.sec reads it (OZEN finding 3: it was written, never read)."""
    sinif = [
        str((r.get("kosul") or {}).get("maliyet_sinifi") or "")
        for r in _rules(settings, "acik")
        if r.get("eylem") == "model"
    ]
    return next((s for s in reversed(sinif) if s in ("ucuz", "iyi")), "")


def cheap_first(settings: dict[str, Any]) -> bool:
    return model_sirasi(settings) == "ucuz"


def instructions(settings: dict[str, Any]) -> list[str]:
    """Lines every agent receives (rota://rules/effective): banned words and the person's own sentences."""
    lines: list[str] = []
    for r in _rules(settings, "acik"):
        k = r.get("kosul") or {}
        if r.get("eylem") == "kelime":
            lines.extend(f'"{w}"' for w in k.get("yasak_kelime") or [])
        elif r.get("eylem") == "serbest" and (r.get("kaynak_metin") or r.get("metin")):
            lines.append(str(r.get("kaynak_metin") or r.get("metin")))
    return lines
