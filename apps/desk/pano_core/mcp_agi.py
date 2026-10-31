"""MCP network, the work layer (ledger #386, MCP-AGI-VE-TARAMA-TASARIM-24EKI sec. 2-4).

- Outside connections (Drive, ElevenLabs, ComfyUI, ...) live in ``dis_baglantilar``: one record per service with the
  person's permission profile (read only / write / spends money) and an optional monthly money cap. Only a person sets
  or changes them; an agent never raises a profile (403).
- ``oner``: from a card's words (rule table, no model call) and the person's connected services, the connections this
  job should use, with one sentence. The proposal joins the card's plan-approval rows (baglantilar.plan_kapisi).
- ``iz_yaz``: the call trace of a card ("Bu is nasil yapildi"): which connection or tool, when, status, spend if known.
  It lives in its own collection ``is_izi`` so a trace line never bumps the card's version.
- Approved recipes: a plan the person approved can be saved as a recipe; the same plan for the same agent, on a card of
  the same project and work type, then runs without a new approval while its connections, their profiles and caps,
  and the monthly cap are unchanged. Money stays on the production door: a paid job counts against the cap, and on a
  connection with no cap every paid job asks the person once (uretim.py).
Secrets stay in the OS keychain (ajanlar.anahtarlik); no record and no answer carries one.
"""

from __future__ import annotations

import os
import re
from typing import Any

from pano_core.kart import (
    Hata,
    _aktif_kira,
    degistir,
    insan,
    insan_sart,
    kart_bul,
    metin,
    oku,
    olay,
    sha256_json,
    yeni_id,
    zaman,
    zarf,
)

KAYIT = "dis_baglantilar"
IZ = "is_izi"
IZ_EN_COK = 3000  # trace lines kept overall (oldest go first); a card shows its own last 50
# service -> what it can do; ``ucretli``: a call costs the person money (profile "harca" needed)
KATALOG: dict[str, dict[str, Any]] = {
    "drive": {"ad": "Google Drive", "yetenek": ("dosya_oku",), "ucretli": False},
    "elevenlabs": {"ad": "ElevenLabs", "yetenek": ("ses",), "ucretli": True, "uretim": True},
    "comfyui": {"ad": "ComfyUI", "yetenek": ("gorsel", "video"), "ucretli": False, "uretim": True, "yerel": True},
    "fal": {"ad": "fal", "yetenek": ("gorsel", "video"), "ucretli": True},
    "replicate": {"ad": "Replicate", "yetenek": ("gorsel", "video"), "ucretli": True},
    "higgsfield": {"ad": "Higgsfield", "yetenek": ("video", "gorsel"), "ucretli": True},
    "runway": {"ad": "Runway", "yetenek": ("video",), "ucretli": True},
    "github": {"ad": "GitHub", "yetenek": ("kod",), "ucretli": False},
    "tarayici": {"ad": "Playwright", "yetenek": ("web",), "ucretli": False},
}
# the work-type table: (capability, plan access, words in the card) - Turkish and English, whole-word starts. A word
# with two meanings only counts in its job's sense: "ses yalitimi" is sound insulation, not a voice; "dolap kapagi" is
# a cupboard door, not a cover image; "film elestirisi" is writing, not a video (audit 25 Eki #3).
IS_TURLERI: tuple[tuple[str, str, str], ...] = (
    ("dosya_oku", "read", r"\b(drive|belge\w*|dok[u\u00fc]man\w*|dosya\w*|document\w*|docs|sheets?|tablo\w*)\b"),
    (
        "ses",
        "send",
        r"\b(ses(?!\s+(yal[\u0131i]t\w*|izolasyon\w*|ge[c\u00e7]irmez\w*|yutucu\w*|sistem\w*|seviye\w*))|sesli"
        r"|seslendir\w*|voice\w*|narrat\w*|podcast\w*|dublaj\w*|dub|anlat[\u0131i]c[\u0131i]\w*)\b",
    ),
    (
        "gorsel",
        "send",
        r"\b(g[o\u00f6]rsel\w*|resim\w*|image\w*|poster\w*|logo\w*|thumbnail\w*|ill[u\u00fc]strasyon\w*"
        r"|kitap\s+kapa\w*|kapak\s+(g[o\u00f6]rsel|tasar[\u0131i]m|resm|foto)\w*|cover\s+(art|image)\w*)\b",
    ),
    (
        "video",
        "send",
        r"\b(video\w*|klip\w*|clip\w*|reels?|animasyon\w*|animation\w*"
        r"|film\w*\b(?!\s+(ele[s\u015f]tiri\w*|incele\w*|yorum\w*|[o\u00f6]neri\w*|analiz\w*|review\w*|liste\w*)))\b",
    ),
    ("kod", "write", r"\b(kod\w*|code|coding|repo\w*|github|commit\w*|pull request)\b"),
    ("web", "read", r"\b(ara[s\u015f]t[\u0131i]r\w*|research\w*|web|site\w*|browse\w*|rakip\w*)\b"),
)
NE = {  # what the connection does in this job (plan card "what"), TR; the screen also says it in EN
    "dosya_oku": "dosya okuyacak",
    "ses": "ses yapacak",
    "gorsel": "g\u00f6rsel yapacak",
    "video": "video yapacak",
    "kod": "kod yazacak",
    "web": "web sayfas\u0131 okuyacak",
}
PROFILLER = ("oku", "yaz", "harca")  # read only / write / spends money
ERISIM_PROFIL = {"read": "oku", "write": "yaz", "send": "harca"}
PROFIL_AD = {"oku": "yaln\u0131z okuma", "yaz": "yazma", "harca": "para harcayabilir"}


def tl(kurus: int | None) -> str:
    """12,50 then the lira sign: the sign after the number, Turkish decimals."""
    if kurus is None:
        return "?"
    return f"{kurus // 100:,}".replace(",", ".") + f",{kurus % 100:02d} \u20ba"


# ---------------------------------------------------------------- outside connections
def kayitlar(store: Any) -> list[dict[str, Any]]:
    L = [x for x in oku(store, KAYIT, []) if isinstance(x, dict)]
    drive = oku(store, "drive", {}) or {}  # Drive connects in Connections > Files (drive.py): it counts as connected
    if isinstance(drive, dict) and drive.get("bagli") and not any(x.get("katalog") == "drive" for x in L):
        L.append(
            {"id": "mcp_drive", "katalog": "drive", "ad": KATALOG["drive"]["ad"], "profil": "oku", "durum": "bagli"}
        )
    return L


def bul(store: Any, ident: str) -> dict[str, Any] | None:
    return next((x for x in kayitlar(store) if ident in (x.get("id"), x.get("katalog"))), None)


def ay_harcama(store: Any, bid: str, ay: str | None = None) -> int:
    """This month's money on one connection: only what Ellipix itself ran (production jobs), never an agent's word."""
    ay = ay or zaman()[:7]
    return sum(
        int(j.get("harcanan_kurus") or 0)
        for j in oku(store, "uretim_isleri", [])
        if j.get("baglanti") == bid and str(j.get("tarih", ""))[:7] == ay
    )


def _gorunum(store: Any, x: dict[str, Any]) -> dict[str, Any]:
    kat = KATALOG.get(str(x.get("katalog")), {})
    return {
        "id": x["id"],
        "katalog": x.get("katalog"),
        "ad": x.get("ad") or kat.get("ad"),
        "yetenek": list(kat.get("yetenek", ())),
        "ucretli": bool(kat.get("ucretli")),
        "profil": x.get("profil", "oku"),
        "tavan_kurus": x.get("tavan_kurus"),
        "birim_kurus": x.get("birim_kurus"),
        "bu_ay_kurus": ay_harcama(store, x["id"]),
        "uc": x.get("uc") or "",
        "anahtar": "var" if x.get("anahtar_var") else "yok",  # never the value
        "durum": x.get("durum", "bagli"),
    }


def _kurus(req: dict[str, Any], key: str) -> int | None:
    v = req.get(key)
    if v is None:
        return None
    if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 100_000_000:
        raise Hata("INVALID_INPUT", f"{key} must be a whole number of kurus (0..100000000) or null.", field=key)
    return v


def liste(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/dis-baglanti: the catalog and the person's connected services (no secret)."""
    return zarf(
        {
            "katalog": [{"id": k, **{f: v for f, v in d.items()}} for k, d in KATALOG.items()],
            "baglantilar": [_gorunum(store, x) for x in kayitlar(store)],
        }
    )


def ekle(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/dis-baglanti {katalog, profil, tavan_kurus?, birim_kurus?, uc?, anahtar?}: only a person."""
    insan_sart(actor, "connect an outside service")
    kat = str(req.get("katalog") or "")
    if kat not in KATALOG:
        raise Hata("INVALID_INPUT", f"katalog must be one of {', '.join(KATALOG)}.", field="katalog")
    profil = str(req.get("profil") or "oku")
    if profil not in PROFILLER:
        raise Hata("INVALID_INPUT", "profil must be oku, yaz or harca.", field="profil")
    uc = str(req.get("uc") or "").strip()
    if uc and not re.match(r"^https?://[\w.\-\[\]:]+(/\S*)?$", uc):
        raise Hata("INVALID_INPUT", "uc must be an http(s) address.", field="uc")
    bid = "mcp_" + kat
    key = str(req.get("anahtar") or "").strip()
    if key:
        from pano_core import ajanlar  # noqa: PLC0415

        try:
            ajanlar.anahtarlik().set_password(ajanlar.SERVICE, bid, key)
        except ajanlar.AnahtarlikYok as e:
            raise Hata("INVALID_INPUT", str(e) + " The key was not saved.", field="anahtar") from e
    tavan, birim = _kurus(req, "tavan_kurus"), _kurus(req, "birim_kurus")

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        x = next((r for r in L if r.get("id") == bid), None)
        if x is None:
            x = {"id": bid, "katalog": kat, "ad": KATALOG[kat]["ad"], "tarih": zaman()}
            L.append(x)
        x.update(profil=profil, durum="bagli", anahtar_var=bool(key) or bool(x.get("anahtar_var")))
        if "tavan_kurus" in req:
            x["tavan_kurus"] = tavan
        if "birim_kurus" in req:
            x["birim_kurus"] = birim
        if uc:
            x["uc"] = uc
        return dict(x)

    x = degistir(store, KAYIT, [], fn)
    olay(store, actor, "dis_baglanti", bid, f"{kat} connected, profile {profil}")
    return zarf(_gorunum(store, x))


def profil_ayarla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/dis-baglanti/profil {id, profil, tavan_kurus?, birim_kurus?}: the permission profile and the
    money cap. Only a person; an agent gets 403 AGENT_CANNOT_APPROVE (it can never raise what it may do)."""
    insan_sart(actor, "change what an outside connection may do")
    ident = metin(req, "id", 3, 40)
    profil = str(req.get("profil") or "")
    if profil not in PROFILLER:
        raise Hata("INVALID_INPUT", "profil must be oku, yaz or harca.", field="profil")
    tavan, birim = _kurus(req, "tavan_kurus"), _kurus(req, "birim_kurus")

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        x = next((r for r in L if r.get("id") == ident), None)
        if x is None:
            raise Hata("NOT_FOUND", f"No outside connection {ident}.", field="id")
        x["profil"] = profil
        if "tavan_kurus" in req:
            x["tavan_kurus"] = tavan
        if "birim_kurus" in req:
            x["birim_kurus"] = birim
        return dict(x)

    x = degistir(store, KAYIT, [], fn)
    olay(store, actor, "dis_profil", ident, f"profile {profil}, cap {x.get('tavan_kurus')}")
    return zarf(_gorunum(store, x))


# ---------------------------------------------------------------- "which connections does this job need" (rules)
def gerekenler(k: dict[str, Any]) -> list[tuple[str, str]]:
    """(capability, plan access) the card's words ask for, in table order; no model call."""
    yazi = " ".join(
        [
            str(k.get("baslik", "")),
            str(k.get("aciklama", "")),
            *(str(o.get("metin", "")) for o in k.get("olcutler") or []),
        ]
    ).casefold()
    return [(cap, erisim) for cap, erisim, rx in IS_TURLERI if re.search(rx, yazi)]


def oner_kart(store: Any, k: dict[str, Any]) -> dict[str, Any]:
    """The proposal for one card: rows in the plan-approval shape plus one sentence, and what has no connection."""
    from pano_core import uretici_yuvalari  # noqa: PLC0415 - uretici_yuvalari imports this module

    bagli = [x for x in kayitlar(store) if x.get("durum", "bagli") == "bagli"]
    rows, eksik, parcalar = [], [], []
    for cap, erisim in gerekenler(k):
        if cap in uretici_yuvalari.YUVALAR:  # who makes it is the person's order, the same one the job will run
            zincir = uretici_yuvalari.zincir(store, cap)
            if not zincir:
                eksik.append(cap)
                continue
            ad = str(zincir[0].get("ad") or zincir[0]["id"])
        else:
            uyan = [x for x in bagli if cap in KATALOG.get(str(x.get("katalog")), {}).get("yetenek", ())]
            if not uyan:
                eksik.append(cap)
                continue
            # this computer first, then the free one, then the paid one
            x = sorted(uyan, key=lambda r: (not KATALOG[r["katalog"]].get("yerel"), KATALOG[r["katalog"]]["ucretli"]))[
                0
            ]
            ad = str(x.get("ad") or KATALOG[x["katalog"]]["ad"])
        row = {"name": ad, "access": erisim, "what": NE[cap]}
        if row not in rows:
            rows.append(row)
            parcalar.append(f"{ad} ile {NE[cap]}")
    cumle = ("Bu i\u015f " + ", ".join(parcalar) + ".") if parcalar else ""
    return {"connections": rows, "cumle": cumle, "eksik": eksik, "yetenek": [c for c, _ in gerekenler(k)]}


def oner(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/kart/oneri?work_id=: the connections this job should use and why, in one sentence."""
    wid = metin(req, "work_id", 3, 60)
    return zarf({"work_id": wid, **oner_kart(store, kart_bul(oku(store, "kartlar", []), wid))})


def profiller(store: Any, rows: list[dict[str, str]]) -> dict[str, dict[str, Any]]:
    """name -> {profil, tavan_kurus, yeter} for plan rows that match a connected service (the plan card shows it)."""
    by = {str(x.get("ad")).casefold(): x for x in kayitlar(store)}
    out = {}
    for r in rows:
        x = by.get(r["name"].casefold())
        if x is not None:
            p = x.get("profil", "oku")
            yeter = PROFILLER.index(p) >= PROFILLER.index(ERISIM_PROFIL[r["access"]])
            out[r["name"]] = {"profil": p, "tavan_kurus": x.get("tavan_kurus"), "yeter": yeter}
    return out


def parmak(store: Any, rows: list[dict[str, str]]) -> Any:
    """What an approval (and a recipe) is bound to besides the rows: each matching connection's profile and caps
    and the monthly cap. A change in any of them asks the person again."""
    from pano_core import harcama  # noqa: PLC0415 - harcama imports kart only

    by = {str(x.get("ad")).casefold(): x for x in kayitlar(store)}
    bag = [
        [
            r["name"],
            (by.get(r["name"].casefold()) or {}).get("profil"),
            (by.get(r["name"].casefold()) or {}).get("tavan_kurus"),
        ]
        for r in rows
    ]
    return [bag, harcama.durum_al(store).get("tavan")]


# ---------------------------------------------------------------- the call trace ("Bu is nasil yapildi")
IZ_DURUM = ("ok", "hata", "bekliyor", "red")


def iz_yaz(
    store: Any,
    actor: dict[str, Any],
    wid: str,
    baglanti: str,
    arac: str,
    durum: str,
    harcama_kurus: int | None = None,
    sure_ms: int | None = None,
    kaynak: str = "ellipix",
    ozet: str = "",
) -> dict[str, Any]:
    row = {
        "id": yeni_id("iz", 10),
        "work_id": wid,
        "tarih": zaman(),
        "kim": actor.get("id"),
        "baglanti": str(baglanti)[:60],
        "arac": str(arac)[:80],
        "durum": durum if durum in IZ_DURUM else "ok",
        "harcama_kurus": harcama_kurus,
        "sure_ms": sure_ms,
        "kaynak": kaynak,  # ellipix: we ran or gated it; ajan: the agent's own report (its word, shown as such)
        "ozet": str(ozet)[:200],
    }

    def fn(L: list[dict[str, Any]]) -> None:
        L.append(row)
        del L[:-IZ_EN_COK]

    degistir(store, IZ, [], fn)
    return row


def iz_oku(store: Any, wid: str, n: int = 50) -> list[dict[str, Any]]:
    return [r for r in oku(store, IZ, []) if r.get("work_id") == wid][-n:]


def iz_ekle(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/kart/iz {work_id, connection, tool, status, spend_kurus?, ms?}: the agent reports one call it made
    to an outside connection (Ellipix does not route it). Only the agent holding the card, or a person."""
    wid = metin(req, "work_id", 3, 60)
    k = kart_bul(oku(store, "kartlar", []), wid)
    if not insan(actor):
        kira = _aktif_kira(k) or {}
        if kira.get("ajan") != actor.get("id") and k.get("atanan") != actor.get("id"):
            raise Hata("SCOPE_DENIED", "Only the agent working on this item can add to its trace.", field="work_id")
    durum = str(req.get("status") or "ok")
    if durum not in IZ_DURUM:
        raise Hata("INVALID_INPUT", f"status must be one of {', '.join(IZ_DURUM)}.", field="status")
    ms = req.get("ms")
    ms = ms if isinstance(ms, int) and not isinstance(ms, bool) and 0 <= ms <= 86_400_000 else None
    row = iz_yaz(
        store,
        actor,
        k["id"],
        metin(req, "connection", 1, 60),
        metin(req, "tool", 1, 80),
        durum,
        _kurus(req, "spend_kurus"),
        ms,
        kaynak="ellipix" if insan(actor) else "ajan",
        ozet=str(req.get("summary") or ""),
    )
    return zarf(row)


def iz_goster(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/kart/iz?work_id=: the card's trace, oldest first."""
    wid = metin(req, "work_id", 3, 60)
    k = kart_bul(oku(store, "kartlar", []), wid)
    rows = iz_oku(store, k["id"])
    bilinen = [r["harcama_kurus"] for r in rows if isinstance(r.get("harcama_kurus"), int)]
    return zarf({"work_id": k["id"], "iz": rows, "toplam_kurus": sum(bilinen) if bilinen else None})


# ---------------------------------------------------------------- approved recipes
def is_turu(k: dict[str, Any]) -> list[str]:
    """The card's work type: the capabilities its words ask for (the rule table), in table order."""
    return [c for c, _ in gerekenler(k)]


def tarif_bul(store: Any, sha: str, ajan: str, k: dict[str, Any]) -> dict[str, Any] | None:
    """A live recipe for this exact plan, this agent and this kind of card: same project, same work type (audit #2:
    a recipe never runs on any card whose words happen to look alike)."""
    return next(
        (
            t
            for t in oku(store, "tarifler", [])
            if t.get("sha") == sha
            and t.get("ajan") == ajan
            and not t.get("arsiv")
            and t.get("proje") == (k.get("proje") or None)
            and t.get("tur") == is_turu(k)
        ),
        None,
    )


def tarif_kaydet(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/tarif {approval_id, ad}: save an approved plan as a recipe. Only a person; only an approved plan."""
    insan_sart(actor, "save a recipe")
    oid = metin(req, "approval_id", 3, 40)
    ad = metin(req, "ad", 1, 80)
    o = next((x for x in oku(store, "onaylar_v2", []) if x.get("id") == oid), None)
    if o is None or o.get("eylem") != "plan":
        raise Hata("NOT_FOUND", f"No plan approval {oid}.", field="approval_id")
    if o.get("durum") != "onaylandi":
        raise Hata("INVALID_INPUT", "Only a plan you approved can become a recipe.", field="approval_id")
    yuk = o.get("yuk") or {}
    rows = yuk.get("baglantilar") or []
    k = kart_bul(oku(store, "kartlar", []), str(yuk.get("work_id") or ""))
    tarif = {
        "id": yeni_id("trf", 8),
        "ad": ad,
        "baglantilar": rows,
        "ajan": yuk.get("ajan"),
        "proje": k.get("proje") or None,  # bound to this project and this work type, never to any card
        "tur": is_turu(k),
        "kaynak_kart": k["id"],
        "sha": sha256_json([rows, parmak(store, rows)]),
        "onay": oid,
        "tarih": zaman(),
    }
    degistir(store, "tarifler", [], lambda L: L.append(tarif))
    olay(store, actor, "tarif", tarif["id"], f"recipe '{ad}' from {oid}")
    return zarf(tarif)


def tarif_liste(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/tarif: saved recipes; ``gecerli`` says whether it still runs without a new approval."""
    out = []
    for t in oku(store, "tarifler", []):
        if t.get("arsiv"):
            continue
        rows = t.get("baglantilar") or []
        ay = zaman()[:7]
        harcanan = sum(  # what the recipe's jobs spent this month (they count against the connection's cap too)
            int(j.get("harcanan_kurus") or 0)
            for j in oku(store, "uretim_isleri", [])
            if j.get("tarif") == t.get("id") and str(j.get("tarih", ""))[:7] == ay
        )
        out.append({**t, "gecerli": t.get("sha") == sha256_json([rows, parmak(store, rows)]), "bu_ay_kurus": harcanan})
    return zarf({"tarifler": out})


def tarif_kaldir(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/tarif/kaldir {id}: archive a recipe (nothing is deleted). Only a person."""
    insan_sart(actor, "archive a recipe")
    tid = metin(req, "id", 3, 40)

    def fn(L: list[dict[str, Any]]) -> None:
        t = next((x for x in L if x.get("id") == tid), None)
        if t is None:
            raise Hata("NOT_FOUND", f"No recipe {tid}.", field="id")
        t["arsiv"] = zaman()

    degistir(store, "tarifler", [], fn)
    return zarf({"id": tid, "arsiv": True})


# audit Tur 10 E3: names that hold secrets in an old project folder; such a file never goes to a cloud model
SIR_DOSYA = re.compile(
    r"^(id_[a-z0-9_]+(\.pub)?|.*\.(pem|key|p12|pfx|jks|keystore|kdbx|ppk|asc|gpg|env)|"
    r"credentials.*|secrets?(\..*)?|\.?netrc|\.?npmrc|\.?pypirc)$",
    re.IGNORECASE,
)


def _sir_dosyasi(rel: str) -> bool:
    parts = [x for x in re.split(r"[\\/]+", rel) if x not in ("", ".")]
    return any(x.startswith(".") for x in parts) or bool(parts and SIR_DOSYA.match(parts[-1]))


def kaynak_oku(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/kaynak?project_id=&folder=&path= (#427): one file (text, 2 MB at most) or one folder level from a
    folder linked to the project, read in place. No folder given: the project's links. The privacy rule (a sensitive
    project only for a local model) is the dispatcher's, on project_id; every read leaves a ledger line."""
    from pano_core import defter  # noqa: PLC0415

    pid = metin(req, "project_id", 1, 80)
    if not getattr(store, "root", ""):  # the cloud desk has no folders of this computer
        raise Hata("NOT_FOUND", "Linked folders are read on the person's own computer only.", field="project_id")
    from hesap import importer  # noqa: PLC0415 - the desk's account side

    P = oku(store, "projeler", [])
    p = next((x for x in P if isinstance(x, dict) and x.get("id") == pid), None)
    if p is None:
        raise Hata("NOT_FOUND", f"No project {pid}.", field="project_id")
    links = [x.get("yol") for x in p.get("kaynak_klasorler") or [] if isinstance(x, dict)]
    folder = str(req.get("folder") or (links[0] if len(links) == 1 else ""))
    if not folder:
        return zarf({"project_id": pid, "folders": links})
    rel = str(req.get("path") or "")
    if req.get("_hedef") != "yerel" and _sir_dosyasi(rel):
        raise Hata(
            "SCOPE_DENIED",
            "Hidden and key files of a linked folder (.env, *.pem, id_*...) are read only by a model on this computer.",
            field="path",
        )
    try:
        out = importer.read_linked(p, folder, rel)
    except importer.ImportError_ as e:
        raise Hata(
            "NOT_FOUND" if e.key in ("source_missing", "source_no_project") else "SCOPE_DENIED", e.text("en")
        ) from e
    defter.write(store, actor, "projeler", p, "kaynak okundu", new=os.path.join(folder, rel))
    return zarf({"project_id": pid, "folder": folder, **out})


ROUTES = {
    ("GET", "/api/v2/kaynak"): kaynak_oku,
    ("GET", "/api/v2/dis-baglanti"): liste,
    ("POST", "/api/v2/dis-baglanti"): ekle,
    ("POST", "/api/v2/dis-baglanti/profil"): profil_ayarla,
    ("GET", "/api/v2/kart/oneri"): oner,
    ("GET", "/api/v2/kart/iz"): iz_goster,
    ("POST", "/api/v2/kart/iz"): iz_ekle,
    ("GET", "/api/v2/tarif"): tarif_liste,
    ("POST", "/api/v2/tarif"): tarif_kaydet,
    ("POST", "/api/v2/tarif/kaldir"): tarif_kaldir,
}
