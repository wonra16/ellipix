"""Care setting (ozen): Hizli / Dengeli / En iyisi. One table for every limit the person's choice moves.

OZEN-AYARI-DENETIM-27EKI section 4.1. Saving tokens is not a product default; it is the person's choice (owner, 27 Oct:
"someone may want to burn tokens for the best"). Every reader takes its number from ``deger(row, level)``, so the
screen, the work package and the code always agree.

Three layers pick the level (section 4.3), the most specific wins: the job's own choice (plan approval card) >
the project's default > the account default (Settings > Care) > ``VARSAYILAN``. ``coz()`` says which layer won.

NOT moved by this setting (section 4.2, the same at every level): the safety gate, private work (local model only),
human work (publish, send, pay), the plan's included-job count, respect for sites (human pace, 429 wait, robots),
system limits (body size, request rate, backup size). None of those numbers live here.
"""

from __future__ import annotations

from typing import Any

SEVIYELER = ("hizli", "dengeli", "en_iyisi")
VARSAYILAN = "dengeli"
KATLAR = ("is", "proje", "hesap")  # job > project > account (the order coz() reads them in)
# older words for the same three steps: the Radar "Kota" select, the research tiers, the deep-research offer
ESKI = {"koru": "hizli", "normal": "dengeli", "bol": "en_iyisi", "standart": "dengeli", "derin": "en_iyisi"}

# row -> {level: value}; None = no ceiling at this level. "okuyan" says who reads it ("" = not wired yet, BORC).
TABLO: dict[str, dict[str, Any]] = {
    # answer ceiling of one model call (max_tokens); a cut answer is marked "unfinished", never passed as whole
    "cevap_tavani": {"hizli": 2_000, "dengeli": 8_000, "en_iyisi": 32_000, "okuyan": "dispatch, teslim_dene, getir"},
    # model order inside a role: price first, or power (price class) first
    "model_sirasi": {"hizli": "fiyat", "dengeli": "fiyat", "en_iyisi": "guc", "okuyan": "ajanlar.sec"},
    # research with the person's own agent: sources / minutes / advisory token budget / helpers
    # shortcut: research sizes are planning numbers (sources, minutes, tokens) until the arena measures the levels
    "arastirma": {
        "hizli": {"sources": 10, "minutes": 5, "tokens": 40_000, "agents": 1},
        "dengeli": {"sources": 30, "minutes": 15, "tokens": 120_000, "agents": 1},
        "en_iyisi": {"sources": 80, "minutes": 45, "tokens": 400_000, "agents": 2},
        "okuyan": "rota_api.research",
    },
    # past the research budget: stop with an interim report and ask "go on?" / only warn. The result is never dropped.
    "arastirma_tavanda": {"hizli": "sor", "dengeli": "sor", "en_iyisi": "uyar", "okuyan": "rota_api.cloud"},
    # deep-research lenses; "daha_iyisi" (how do we do it better) is in every level (finding 9)
    "mercek": {"hizli": 2, "dengeli": 4, "en_iyisi": 6, "okuyan": "radar.insights"},
    "radar_puanlama": {"hizli": 200, "dengeli": 400, "en_iyisi": 1_000, "okuyan": "radar.scan"},
    "radar_ilk_kaynak": {"hizli": 4, "dengeli": 8, "en_iyisi": 20, "okuyan": "radar.scan"},
    # characters of the person's notes that travel with a card to the agent, newest first
    "kart_notu": {"hizli": 1_600, "dengeli": 6_000, "en_iyisi": None, "okuyan": "kart.baglam"},
    # the delivery check asks a model for the difference list (Hizli measures only)
    "teslim_model": {"hizli": False, "dengeli": True, "en_iyisi": True, "okuyan": "teslim_dene"},
    # "this job is big, split it?" threshold in the agent's own tokens
    "bolme_esigi": {"hizli": 30_000, "dengeli": 100_000, "en_iyisi": None, "okuyan": "ajanlar.sec"},
    # "the strongest model is not needed for this small job" warning
    "guclu_model_uyarisi": {"hizli": True, "dengeli": True, "en_iyisi": False, "okuyan": "uyari"},
    # plan card estimate per level against the plan's own (Dengeli) estimate
    # shortcut: estimate multipliers are planning numbers until the arena runs one pack at all three levels
    "tahmin_carpani": {"hizli": 0.5, "dengeli": 1.0, "en_iyisi": 2.5, "okuyan": "plan onay karti"},
    # MCP answer detail when the agent does not ask: the job's level (an answer that carries data.ozen)
    "mcp_ayrinti": {"hizli": "short", "dengeli": "short", "en_iyisi": "full", "okuyan": "rota_mcp.server.ayrinti"},
    # the research package's check / refute round (radar-research skill section 9 follows it)
    "dogrulama_turu": {
        "hizli": "orneklem",
        "dengeli": "tam",
        "en_iyisi": "tam_iki_model",
        "okuyan": "rota_api.research",
    },
    # examples per source on a quality bar board
    "cita_ornek": {"hizli": 4, "dengeli": 8, "en_iyisi": 15, "okuyan": "radar.cita_topla"},
    # times an X draft that fails a gate is written before "look yourself"
    "taslak_deneme": {"hizli": 1, "dengeli": 2, "en_iyisi": 3, "okuyan": "radar.xmasa"},
    # clarifying questions a new plan asks
    "netlestirme_sorusu": {"hizli": 1, "dengeli": 3, "en_iyisi": 5, "okuyan": "plan.hayal"},
    # not wired: Dengeli / En iyisi would send the person's interests to a model off this computer, which the
    # owner has not decided (OZEN finding 8, docs/BORC.md); the screen says "not wired"
    "radar_beyni": {"hizli": "kural", "dengeli": "yerel", "en_iyisi": "en_guclu", "okuyan": ""},
}


def seviye(v: Any) -> str:
    """A level from any of our words for it; '' when it is none of them (the caller falls back to the next layer)."""
    s = str(v or "").strip()
    return s if s in SEVIYELER else ESKI.get(s, "")


def deger(satir: str, sev: str) -> Any:
    """The limit of one row at one level. An unknown level reads the default level (never a silent cheaper one)."""
    return TABLO[satir][seviye(sev) or VARSAYILAN]


def coz(is_: Any = "", proje: Any = "", hesap: Any = "") -> tuple[str, str]:
    """(level, which layer chose it): the job's own choice > the project's default > the account default."""
    for kat, v in zip(KATLAR, (is_, proje, hesap), strict=True):
        if seviye(v):
            return seviye(v), kat
    return VARSAYILAN, "varsayilan"


def bagli_mi(satir: str) -> bool:
    return bool(TABLO[satir]["okuyan"])


def tablo() -> list[dict[str, Any]]:
    """The table as the screen shows it: one row per limit, the three values and whether code reads it."""
    return [{"sinir": k, **{s: r[s] for s in SEVIYELER}, "bagli": bool(r["okuyan"])} for k, r in TABLO.items()]


def mercekler(lenses: list[str], sev: str) -> list[str]:
    """The first N lenses of the level; the "do it better" lens is never left out (finding 9)."""
    n = int(deger("mercek", sev))
    out = lenses[: max(1, n - 1)] if "daha_iyisi" in lenses else lenses[:n]
    return out + ["daha_iyisi"] if "daha_iyisi" in lenses and "daha_iyisi" not in out else out
