"""Agent usage and the monthly token cap (Paperclip gap 2, SIRA item 9; karar #391: no credits, no money on the gate).

- A card's usage is the desk's own count of the session transcript (``kullanim_dokum``: the Claude Code Stop hook
  points at the transcript, yerel/ajan_bagla recounts it). What an agent reports itself (``usage`` on
  step_submit / work_submit) is kept on the card but never counted: no count = "count unknown", never zero.
- The person sets one monthly token cap per workspace (``harcama.aylik_jeton``, the share of their own agent plan
  they give Ellipix work). The server enforces it: at the cap an agent gets no new lease (``BUDGET_CAP``), the person
  sees one honest sentence. No cap set = no limit (the free local copy has no meter, #391).
- The card says "this job ~X tokens, ~Y% of your plan" from the same numbers.
"""

from __future__ import annotations

from typing import Any

from pano_core.kart import Hata, degistir, insan_sart, m, oku, olay, simdi, zarf

KAYIT = "harcama"
TAVAN_UST = 10**12  # a typo guard, not a business limit
JETON_UST = 10**9  # one report can never claim more than this


def temiz(u: Any) -> dict[str, Any] | None:
    """A usage report as we keep it: ints >= 0, a short model name; anything else is dropped (trust boundary)."""
    if not isinstance(u, dict):
        return None
    out: dict[str, Any] = {}
    for k in ("tokens_in", "tokens_out", "turns"):
        v = u.get(k)
        if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= JETON_UST:
            out[k] = v
    if isinstance(u.get("model"), str):
        out["model"] = u["model"][:80]
    if u.get("source") in ("client_report", "ccusage", "estimate", "transcript"):
        out["source"] = u["source"]
    return out if ("tokens_in" in out or "tokens_out" in out) else None


def jeton(k: dict[str, Any]) -> int | None:
    """The counted total, or None when nobody counted this job (an agent's own report is not a count)."""
    d = k.get("kullanim_dokum")
    return int(d.get("tokens_in", 0)) + int(d.get("tokens_out", 0)) if isinstance(d, dict) else None


def ay() -> str:
    return simdi().strftime("%Y-%m")


def _ayin(kartlar: list[dict[str, Any]], donem: str) -> list[dict[str, Any]]:
    return [k for k in kartlar if isinstance(k, dict) and str(k.get("kullanim_tarih", "")).startswith(donem)]


def ay_toplami(kartlar: list[dict[str, Any]], donem: str) -> int:
    return sum(jeton(k) or 0 for k in _ayin(kartlar, donem))


def sayilmayan(kartlar: list[dict[str, Any]], donem: str) -> int:
    """This month's jobs with no count (a client without the hook): the cap cannot see them, the screen says so."""
    return sum(1 for k in _ayin(kartlar, donem) if jeton(k) is None)


def hesapla(kayit: Any, kullanilan: int, donem: str, sayilmadi: int = 0) -> dict[str, Any]:
    tavan = (kayit or {}).get("aylik_jeton") if isinstance(kayit, dict) else None
    tavan = tavan if isinstance(tavan, int) and tavan > 0 else None
    return {
        "ay": donem,
        "kullanilan": kullanilan,
        "tavan": tavan,
        "yuzde": round(100 * kullanilan / tavan) if tavan else None,
        "doldu": bool(tavan and kullanilan >= tavan),
        "uncounted_jobs": sayilmadi,
    }


def durum_al(store: Any) -> dict[str, Any]:
    donem = ay()
    kartlar = oku(store, "kartlar", [])
    return hesapla(oku(store, KAYIT, {}), ay_toplami(kartlar, donem), donem, sayilmayan(kartlar, donem))


def _sayi(n: int) -> str:
    return f"{n:,}".replace(",", ".")  # Turkish thousands mark


def doldu_mesaji(d: dict[str, Any]) -> str:
    return m("tavan_doldu", kullanilan=_sayi(d["kullanilan"]), tavan=_sayi(d["tavan"])) if d["doldu"] else ""


def kontrol(store: Any) -> None:
    """The server's own gate before an agent starts new work: never the agent's word."""
    d = durum_al(store)
    if d["doldu"]:
        raise Hata(
            "BUDGET_CAP",
            doldu_mesaji(d),
            data={"month": d["ay"], "used_tokens": d["kullanilan"], "cap_tokens": d["tavan"]},
            fix_hint="Stop here and tell the person: the monthly token cap they set is reached; they can raise it.",
        )


def kart_ozeti(k: dict[str, Any], d: dict[str, Any]) -> dict[str, Any]:
    n = jeton(k)
    return {
        "tokens": n,
        "share_of_plan": round(100 * n / d["tavan"]) if n is not None and d.get("tavan") else None,
        "source": "transcript" if n is not None else "unknown",
    }


def goster(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/harcama: this month's tokens against the cap (no money, #391)."""
    return zarf(durum_al(store))


def ayarla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/harcama {aylik_jeton: int | null}: only a person sets or lifts the cap."""
    insan_sart(actor, "change the token cap")
    v = req.get("aylik_jeton")
    if v is not None and (not isinstance(v, int) or isinstance(v, bool) or not 0 < v <= TAVAN_UST):
        raise Hata(
            "INVALID_INPUT", "aylik_jeton must be a whole number above 0, or null for no cap.", field="aylik_jeton"
        )
    degistir(store, KAYIT, {}, lambda D: D.update(aylik_jeton=v))
    olay(store, actor, "harcama_tavan", KAYIT, f"monthly token cap {v}")
    return zarf(durum_al(store))


ROUTES = {
    ("GET", "/api/v2/harcama"): goster,
    ("POST", "/api/v2/harcama"): ayarla,
}
