"""Connections: one record for every agent, folder and app Ellipix works with (Tur 2b steps 10-11, BAGLANTI-MIMARISI c).

- One collection ``baglantilar`` (``<data>/veri/baglantilar.json``) holds every agent: the old "ajanlar" records
  (Settings > Agents, ``agt_*``, and the canvas' ``ajn_*`` records, which share that same file) and the agent apps
  connected with "Bagla" (``bag_*``). Ids are kept, nothing is deleted: the old file stays where it is and is read
  again on every listing (an idempotent merge), so an older writer never splits the list.
- No secret in the record: only ``anahtar_ref`` (the name of the keychain entry or key file), never the value.
- One selector ``secilebilir(kayit, yer, proje)`` answers for the card's Assign menu, the Assistant, the Arena and
  Radar: (selectable, reason code). The screen turns the code into one sentence (TR and EN).
- Step 11: per connection "allow / ask first / off" on three classes (read, work, send outside), project access and
  "recent work" in plain words. ``kapi`` is the gate the MCP server calls before every tool call of a connection:
  off -> refused, ask first -> an approval card on Today (one approval lets one call through), allow -> go.
"""

from __future__ import annotations

import copy
import json
import re
from typing import Any

from pano_core import ajanlar
from pano_core.kart import (
    Hata,
    _aktif_kira,
    baglanti_adi,
    degistir,
    insan,
    insan_sart,
    kart_bul,
    m,
    metin,
    oku,
    olay,
    sha256_json,
    yeni_id,
    zaman,
    zarf,
)

KAYIT = "baglantilar"
SINIFLAR = ("oku", "yaz", "dis")  # read / do work / send outside or spend
SEVIYELER = ("izin", "sor", "kapali")  # allow / ask first / off
VARSAYILAN_IZIN = {"oku": "izin", "yaz": "izin", "dis": "sor"}
YERLER = ("ata", "asistan", "arena", "radar")
IDE = ajanlar.AGENT_APPS  # run on this computer; their model is in the cloud (vision sec. 198)
# ellipix.mjs client ids -> record provider names
ISTEMCI = {
    "claude": "claude_code",
    "claude-desktop": "claude_desktop",
    "codex": "codex",
    "cursor": "cursor",
    "gemini": "gemini_cli",
    "opencode": "opencode",
}
AD = {
    "claude_code": "Claude Code",
    "claude_desktop": "Claude Desktop",
    "codex": "Codex",
    "cursor": "Cursor",
    "opencode": "OpenCode",
    "gemini_cli": "Gemini CLI",
}
LOOPBACK = ("127.0.0.1", "localhost", "::1", "[::1]")
# Tools that send something outside or spend: our research_run, and the in-app CLI agent's shell and web fetch
# (pano_core.dispatch asks this gate with Claude Code's own tool names): a command can reach any network, so it
# falls under "send outside", whose default is "ask first" (d1, 27 Oct)
DIS_ARACLAR: frozenset[str] = frozenset({"research_run", "Bash", "PowerShell", "WebFetch"})
ARAC_ADI = re.compile(r"[a-z][a-z0-9_]{1,39}")  # an MCP tool name as the server sends it (no dots, no spaces)
SERBEST = frozenset({"session_info", "connection_test", "call_validate"})  # always answer: who am I, is it on
OLAY_CUMLE = {  # event type -> sentence key on the screen ("Son isler")
    "work_claim": "aldi",
    "work_renew": "aldi",
    "step_submit": "adim",
    "work_submit": "teslim",
    "work_handoff": "devir",
    "note_add": "not",
    "work_create": "yeni",
    "work_update": "guncelle",
    "human_ask": "sordu",
    "canvas_propose": "oneri",
    "izin_red": "red",
    "izin_sor": "izin_istedi",
    "plan_sor": "plan_sordu",
}


# ---------------------------------------------------------------- the record
def _yeni(**k: Any) -> dict[str, Any]:
    rec: dict[str, Any] = {
        "bolum": "ajan",
        "rol": "",
        "izin": dict(VARSAYILAN_IZIN),
        "erisim": {"projeler": "hepsi"},
        "saglik": {"durum": "bilinmiyor"},
        "arena": None,
        "olusturan": "kisi",
        "tarih": zaman(),
    }
    rec.update(k)
    return rec


def _tur(a: dict[str, Any]) -> str:
    from urllib.parse import urlparse

    sag = str(a.get("saglayici") or "")
    if sag in IDE:
        return "ide"
    if sag == "yerel" or (urlparse(ajanlar.uc_oku(a)).hostname or "") in LOOPBACK:
        return "yerel_model"
    return "bulut_model"


def _yetenek(tur: str) -> list[str]:
    return {
        "ide": ["is_alir", "kod", "dosya", "web", "tarama"],
        "yerel_model": ["sohbet", "tarama"],
        "bulut_model": ["sohbet", "tarama"],
    }[tur]


def _eski_kayit(a: dict[str, Any]) -> dict[str, Any]:
    """An old Settings > Agents / canvas record as a connection (mirrored fields only; never the key)."""
    tur = _tur(a)
    yer = ajanlar.model_yeri(a)  # the one privacy rule
    sag = "gemini" if a.get("saglayici") == "google" else str(a.get("saglayici") or "")
    return {
        "id": str(a["id"])[:40],
        "tur": tur,
        "saglayici": sag,
        "ad": str(a.get("ad") or AD.get(sag) or sag)[:40],
        "model": str(a.get("model") or "")[:80],
        "uc_var": bool(a.get("uc_var") or a.get("uc")) and tur == "yerel_model",  # the address stays in the keychain
        # a computer with no keychain keeps the address in the file (uc_tasi); without it the model is unreachable
        "uc": str(a.get("uc") or "")[:200] if tur == "yerel_model" else "",
        "rol": str(a.get("rol") or "")[:40],
        "yetenek": _yetenek(tur),
        "gizli_is_uygun": yer == "bilgisayar",  # private work never leaves the computer (PRIVACY_LOCAL_ONLY)
        "veri_yeri": yer,
        "bu_bilgisayarda": a.get("bu_bilgisayarda") is True,
        "anahtar_ref": str(a["id"]) if a.get("anahtar_var") else "",
        "durum": "kaldirildi" if a.get("arsiv") else str(a.get("durum") or "eklendi"),
        "kaynak": "ajanlar",
    }


AYNA = (
    "tur", "saglayici", "ad", "model", "uc", "rol", "yetenek", "gizli_is_uygun", "veri_yeri", "bu_bilgisayarda",
    "anahtar_ref",
)  # fmt: skip


def _birlestir(L: list[dict[str, Any]], gelen: dict[str, Any]) -> bool:
    """Upsert by id; the person's own settings (izin, erisim, a renamed ad) are never overwritten. True = changed."""
    var = next((x for x in L if x.get("id") == gelen["id"]), None)
    if var is None:
        yeni = _yeni(**gelen)
        if gelen.get("kaynak") == "bagla":  # connected again: a new id, but the person's own limits stay (B12)
            eski = next(
                (x for x in reversed(L) if x.get("kaynak") == "bagla" and x.get("saglayici") == gelen["saglayici"]),
                None,
            )
            yeni.update({k: eski[k] for k in ("izin", "erisim") if eski and k in eski})
        L.append(yeni)
        return True
    degisti = False
    for k in (*AYNA, "durum"):
        if k in gelen and var.get(k) != gelen[k] and not (k == "ad" and var.get("ad_kisi")):
            var[k] = gelen[k]
            degisti = True
    return degisti


def _bos() -> dict[str, Any]:
    return {"surum": 1, "baglantilar": []}


def kayitlar(store: Any) -> list[dict[str, Any]]:
    """Every connection, after merging the old "ajanlar" file (first call = the one-time migration, c.2). Writes only
    when something changed, so reading is free once the two agree."""
    eski = [a for a in oku(store, "ajanlar", []) if isinstance(a, dict) and a.get("id")]
    D = oku(store, KAYIT, _bos())
    L = D.get("baglantilar") or []
    probe = copy.deepcopy(L)
    if not any([_birlestir(probe, _eski_kayit(a)) for a in eski]) and D.get("goc"):
        return L  # nothing new: no write

    def fn(D: dict[str, Any]) -> list[dict[str, Any]]:
        L = D.setdefault("baglantilar", [])
        for a in eski:
            _birlestir(L, _eski_kayit(a))
        if not D.get("goc"):  # the count goes to the record (and the proof file), never to the screen
            D["goc"] = {"tarih": zaman(), "ajanlar": len(eski), "kayit": len(L)}
        return list(L)

    out: list[dict[str, Any]] = degistir(store, KAYIT, _bos(), fn)
    return out


def ide_esitle(store: Any, ajanlar_listesi: list[dict[str, Any]]) -> None:
    """The agent apps "Bagla" connected (ellipix.mjs agents): each connection id becomes a record (c.2 step 3); one
    taken back stays with durum "kaldirildi" (its events keep pointing at it)."""
    gelen = []
    for a in ajanlar_listesi:
        sag = ISTEMCI.get(str(a.get("id")))
        bag = str(a.get("baglanti") or "")
        if not sag or not bag.startswith("bag_"):
            continue
        gelen.append(
            {
                "id": bag,
                "tur": "ide",
                "saglayici": sag,
                "ad": AD[sag],
                "yetenek": _yetenek("ide"),
                "gizli_is_uygun": False,  # the app runs here, but its model is in the cloud
                "veri_yeri": "bulut",
                "anahtar_ref": bag,
                "durum": "bagli" if a.get("bagli") and not a.get("eski") else "eski",
                "kurulum": {"girdi": {"dosya": str(a.get("dosya") or "")}},
                "kaynak": "bagla",
            }
        )
    D = oku(store, KAYIT, _bos())
    canli = {g["id"] for g in gelen}
    gone = [
        x["id"]
        for x in D.get("baglantilar") or []
        if x.get("kaynak") == "bagla" and x["id"] not in canli and x.get("durum") != "kaldirildi"
    ]
    if not gelen and not gone:
        return
    probe = copy.deepcopy(D.get("baglantilar") or [])
    if not any([_birlestir(probe, g) for g in gelen]) and not gone and D.get("goc"):
        return

    def fn(D: dict[str, Any]) -> None:
        L = D.setdefault("baglantilar", [])
        for g in gelen:
            _birlestir(L, g)
        for x in L:
            if x["id"] in gone:
                x["durum"] = "kaldirildi"

    degistir(store, KAYIT, _bos(), fn)


def bul(store: Any, ident: str) -> dict[str, Any] | None:
    return next((x for x in oku(store, KAYIT, _bos()).get("baglantilar") or [] if x.get("id") == ident), None)


def _proje(store: Any, pid: str) -> dict[str, Any] | None:
    if not pid:
        return None
    P = oku(store, "projeler", [])
    P = P.get("projeler", []) if isinstance(P, dict) else P
    return next((p for p in P if isinstance(p, dict) and p.get("id") == pid), None) or {"id": pid}


# ---------------------------------------------------------------- the one selector (c.3)
def secilebilir(k: dict[str, Any], yer: str, proje: dict[str, Any] | None = None) -> tuple[bool, str]:
    """(selectable, reason code) for one record at one place. Codes: kaldirildi, eski, yetenek, izin_kapali, erisim,
    hassas. The screen says each in one sentence; '' = selectable."""
    if k.get("durum") == "kaldirildi":
        return False, "kaldirildi"
    izin = {**VARSAYILAN_IZIN, **(k.get("izin") or {})}
    tur, yet = k.get("tur"), set(k.get("yetenek") or [])
    if yer == "ata":
        if "is_alir" not in yet:
            return False, "yetenek"
        if izin["yaz"] == "kapali":
            return False, "izin_kapali"
        if k.get("durum") == "eski":
            return False, "eski"
    elif yer == "asistan":
        if tur not in ("yerel_model", "bulut_model"):
            return False, "yetenek"  # an agent app chats in its own window
    elif yer == "radar":
        if "tarama" not in yet:
            return False, "yetenek"
    elif yer != "arena":
        raise Hata("INVALID_INPUT", f"yer must be one of {', '.join(YERLER)}.", field="yer")
    if izin["oku"] == "kapali" and yer != "asistan":
        return False, "izin_kapali"
    if proje:
        projeler = (k.get("erisim") or {}).get("projeler", "hepsi")
        if projeler != "hepsi" and proje.get("id") not in projeler:
            return False, "erisim"
        if (proje.get("hassas") or proje.get("gizli")) and not ajanlar.yerel_mi(k):  # never a stored flag
            return False, "hassas"
    return True, ""


def _gorunum(k: dict[str, Any], yer: str, proje: dict[str, Any] | None) -> dict[str, Any]:
    ok, neden = secilebilir(k, yer, proje) if yer else (True, "")
    return {
        **{f: k.get(f) for f in ("id", "ad", "tur", "saglayici", "model", "rol", "veri_yeri", "gizli_is_uygun")},
        "izin": {**VARSAYILAN_IZIN, **(k.get("izin") or {})},
        "erisim": k.get("erisim") or {"projeler": "hepsi"},
        "durum": k.get("durum"),
        "anahtar": "var" if k.get("anahtar_ref") else "yok",  # never the value, never even the name
        "secilebilir": ok,
        "neden": neden,
    }


def liste(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/baglantilar?yer=ata|asistan|arena|radar&proje=prj_x&hassas=1"""
    yer = str(req.get("yer") or "")
    if yer and yer not in YERLER:
        raise Hata("INVALID_INPUT", f"yer must be one of {', '.join(YERLER)}.", field="yer")
    proje = _proje(store, str(req.get("proje") or ""))
    if str(req.get("hassas", "")).lower() in ("1", "true"):
        proje = {**(proje or {}), "hassas": True}
    rows = [_gorunum(k, yer, proje) for k in kayitlar(store)]
    if not insan(actor):  # an agent sees its own record only
        rows = [r for r in rows if r["id"] == actor.get("id")]
    return zarf({"baglantilar": rows})


def is_verilmez(store: Any, ident: str) -> bool:
    """Model runs (Assistant jobs, Radar scans, plan steps: ajanlar.sec): a connection taken back, or one whose
    "do work" is off, gets no job. Unknown ids keep the old rules."""
    k = bul(store, ident)
    return bool(k) and (k.get("durum") == "kaldirildi" or (k.get("izin") or {}).get("yaz") == "kapali")


def secilebilir_mi(store: Any, ident: str, yer: str, pid: str = "") -> tuple[bool, str]:
    k = bul(store, ident)
    if k is None:
        return True, ""  # not in the record (an id the record has not seen yet): the old rules decide
    return secilebilir(k, yer, _proje(store, pid))


# ---------------------------------------------------------------- step 11: permissions, access, recent work
def ayarla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/baglantilar/ayar {id, izin?: {oku|yaz|dis: izin|sor|kapali}, erisim?: {projeler}, ad?}"""
    insan_sart(actor, "change what a connection may do")
    ident = metin(req, "id", 3, 40)
    izin = req.get("izin") if isinstance(req.get("izin"), dict) else {}
    for s, v in izin.items():
        if s not in SINIFLAR or v not in SEVIYELER:
            raise Hata("INVALID_INPUT", "izin: {oku|yaz|dis: izin|sor|kapali}.", field="izin")
    erisim = req.get("erisim")
    if erisim is not None:
        p = erisim.get("projeler") if isinstance(erisim, dict) else None
        if not (p == "hepsi" or (isinstance(p, list) and all(isinstance(x, str) and len(x) <= 40 for x in p))):
            raise Hata("INVALID_INPUT", 'erisim.projeler must be "hepsi" or a list of project ids.', field="erisim")
    kayitlar(store)

    def fn(D: dict[str, Any]) -> dict[str, Any]:
        k = next((x for x in D.get("baglantilar") or [] if x.get("id") == ident), None)
        if k is None:
            raise Hata("NOT_FOUND", f"No connection {ident}.", field="id")
        k["izin"] = {**VARSAYILAN_IZIN, **(k.get("izin") or {}), **izin}
        if erisim is not None:
            k["erisim"] = {"projeler": erisim["projeler"]}
        if req.get("ad"):
            k["ad"], k["ad_kisi"] = metin(req, "ad", 1, 40), True
        return dict(k)

    k = degistir(store, KAYIT, _bos(), fn)
    olay(store, actor, "baglanti_ayar", ident, f"izin {k['izin']} erisim {k.get('erisim')}")
    return zarf(_gorunum(k, "", None))


def sinif(arac: str, salt_okur: bool) -> str:
    return "dis" if arac in DIS_ARACLAR else "oku" if salt_okur else "yaz"


def _kart_projesi(store: Any, req: dict[str, Any]) -> str:
    ident = str(req.get("work_id") or req.get("id") or "")
    if not ident:
        return ""
    k = next((x for x in oku(store, "kartlar", []) if ident in (x.get("id"), x.get("card_id"))), None)
    return str((k or {}).get("proje") or "")


def kapi(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/baglantilar/kapi {arac, salt_okur, args}: the MCP server asks before every tool call of a
    connection. Answer {karar: izin | kapali | bekliyor, ...}. The person's yes on Today lets one call through."""
    arac = metin(req, "arac", 1, 60)
    me = str(actor.get("id") or "")
    k = bul(store, me) if me.startswith("bag_") else None
    if k is None or arac in SERBEST:
        return zarf({"karar": "izin"})  # the desk's own key, an unknown id: Tur 2a rules (key guard) apply
    from pano_core import guvenlik  # noqa: PLC0415 - imports kart only

    s = sinif(arac, str(req.get("salt_okur")).lower() in ("1", "true"))
    if guvenlik.durduruldu(store):  # #406: the person's stop switch answers every gate call
        return zarf({"karar": "kapali", "neden": "durdur", "sinif": s})
    seviye = {**VARSAYILAN_IZIN, **(k.get("izin") or {})}[s]
    args = req.get("args")
    if isinstance(args, str):  # a GET carries it as JSON text
        try:
            args = json.loads(args)
        except ValueError:
            args = {}
    args = args if isinstance(args, dict) else {}
    pid = _kart_projesi(store, args)
    wid = str(args.get("work_id") or "")
    _activity(
        store,
        me,
        s,
        wid or str(args.get("id") or "") or str(args.get("project_id") or args.get("project") or pid or ""),
    )

    def iz(durum: str) -> None:  # the card's trace ("Bu is nasil yapildi", #386): every gated call naming a card
        if not wid:
            return
        from pano_core import mcp_agi  # noqa: PLC0415

        try:
            kk = kart_bul(oku(store, "kartlar", []), wid)
        except Hata:
            return  # an unknown card id: the tool itself answers NOT_FOUND
        # audit #5: only on a card this connection holds or was given, and only a real tool name; anything else
        # would let one agent write "Ellipix saw" rows onto another agent's card
        if me not in ((_aktif_kira(kk) or {}).get("ajan"), kk.get("atanan")) or not ARAC_ADI.fullmatch(arac):
            return
        mcp_agi.iz_yaz(store, actor, wid, str(k.get("ad") or me), arac, durum)

    neden_sor = ""
    if s == "dis" and seviye == "izin":
        # #406 Rule of Two: after outside text, or with a secret in the arguments, outward waits for the person
        if guvenlik.bayrakli(store, me):
            seviye, neden_sor = "sor", "dis_metin"
        elif guvenlik.sirlar(store, args):
            seviye, neden_sor = "sor", "sir"
    if arac in guvenlik.DIS_METIN_ARACLARI:
        guvenlik.isaretle(store, me, arac)
    izi = guvenlik.arg_izi(args)
    projeler = (k.get("erisim") or {}).get("projeler", "hepsi")
    if pid and projeler != "hepsi" and pid not in projeler:
        olay(store, actor, "izin_red", pid, f"{arac}: project not shared with this connection", arac=arac)
        iz("red")
        return zarf({"karar": "kapali", "neden": "erisim", "sinif": s})
    if seviye == "izin":
        iz("ok")
        return zarf({"karar": "izin", "sinif": s})
    if seviye == "kapali":
        olay(store, actor, "izin_red", arac, f"{arac}: class {s} is off for this connection", arac=arac)
        iz("red")
        return zarf({"karar": "kapali", "neden": "izin_kapali", "sinif": s})
    out: dict[str, Any] = {}

    def fn(L: list[dict[str, Any]]) -> None:
        mine = [
            o
            for o in L
            if o.get("eylem") == "arac"
            and o.get("kimden") == me
            and (o.get("yuk") or {}).get("arac") == arac
            and (o.get("yuk") or {}).get("args_sha", izi) == izi  # #406: the yes is for these exact arguments
        ]
        yes = next((o for o in mine if guvenlik.onay_gecerli(store, o) and not o.get("kullanildi")), None)
        if yes is not None:  # one yes = one call
            yes["kullanildi"] = zaman()
            out.update(karar="izin", onay=yes["id"])
            return
        wait = next((o for o in mine if o.get("durum") == "bekliyor"), None)
        if wait is None:
            wait = {
                "id": yeni_id("apr", 10),
                "baslik": m("izin_sor_baslik", ad=k.get("ad") or me, eylem=m("izin_sinif_" + s)),
                "eylem": "arac",
                "yuk": {
                    "arac": arac,
                    "sinif": s,
                    "baglanti": me,
                    "args_sha": izi,
                    **({"neden": neden_sor} if neden_sor else {}),
                },
                "neden": m("izin_sor_neden", arac=arac),
                "durum": "bekliyor",
                "kim": "sahibi",
                "kimden": me,
                "proje": pid or None,
                "tarih": zaman(),
            }
            L.append(wait)
            out["yeni"] = True
        out.update(karar="bekliyor", onay=wait["id"])

    degistir(store, "onaylar_v2", [], fn)
    if out.get("yeni"):
        olay(store, actor, "izin_sor", out["onay"], f"{arac}: waiting for the person", arac=arac)
    iz("ok" if out["karar"] == "izin" else "bekliyor")
    return zarf({"karar": out["karar"], "onay": out["onay"], "sinif": s})


# ---------------------------------------------------------------- plan-approval card (MCP-AGI 2.1, SIRA item 9)
PLAN_ERISIM = {"read": "oku", "write": "yaz", "send": "dis"}
PLAN_EN_COK = 10


def plan_temiz(plan: Any) -> list[dict[str, str]]:
    """work_claim's optional plan: {connections: [{name, access: read|write|send, what}]}; [] = no plan."""
    if plan is None:
        return []
    rows = plan.get("connections") if isinstance(plan, dict) else None
    if not isinstance(rows, list) or len(rows) > PLAN_EN_COK:
        raise Hata("INVALID_INPUT", f"plan.connections must be a list of at most {PLAN_EN_COK}.", field="plan")
    out = []
    for r in rows:
        if not isinstance(r, dict) or r.get("access") not in PLAN_ERISIM or not str(r.get("name") or "").strip():
            raise Hata(
                "INVALID_INPUT",
                'each plan connection needs {"name": "Drive", "access": "read|write|send", "what": "..."}.',
                field="plan",
            )
        out.append(
            {"name": str(r["name"]).strip()[:40], "access": r["access"], "what": str(r.get("what") or "").strip()[:120]}
        )
    return out


def _satir(r: dict[str, Any]) -> tuple[str, Any]:
    return str(r.get("name", "")).casefold(), r.get("access")


def plan_cikar(o: dict[str, Any], cikar: Any) -> None:
    """The person approves a plan without some rows: ``cikar`` = "oneri" (every row the desk suggested) or a list of
    connection names. The approved rows are what is left; the dropped ones are kept beside them for the record."""
    rows = list((o.get("yuk") or {}).get("baglantilar") or [])
    if cikar == "oneri":
        drop = [r for r in rows if r.get("suggested")]
    elif isinstance(cikar, list) and all(isinstance(n, str) for n in cikar):
        names = {n.casefold() for n in cikar}
        drop = [r for r in rows if str(r.get("name", "")).casefold() in names]
    else:
        raise ValueError("cikar")  # w_card_decision answers it like its other bad fields
    o["yuk"]["baglantilar"] = [r for r in rows if r not in drop]
    o["yuk"]["cikarilan"] = drop


def plan_kapisi(store: Any, actor: dict[str, Any], wid: str, plan: Any) -> dict[str, Any] | None:
    """Before an agent runs a job that uses outside connections, the person sees "this job will use these
    connections and read / write this" and approves it on Today. What it needs is the card's own contract (the
    person's ``baglantilar`` on Assign) plus whatever the agent adds in its plan; the agent can add, never remove.
    The desk's own suggestions join as optional rows: the person may approve without them (plan_cikar), and a
    turned-down plan that carried them asks again without them.
    The approval is bound to this card, this exact list and this agent (a changed list or another agent asks
    again); only a person decides (w_card_decision). No amount on the card (#371). This is the declared plan: an
    outside MCP server that Ellipix does not route is not seen here."""
    if insan(actor):
        return None
    k = kart_bul(oku(store, "kartlar", []), wid)
    if k.get("atanan") and k["atanan"] != actor.get("id"):
        return None  # work_claim refuses this agent anyway: no card on Today for it
    from pano_core import mcp_agi  # noqa: PLC0415 - mcp_agi imports kart only

    po = k.get("plan_onay") or {}
    onceki = next((x for x in oku(store, "onaylar_v2", []) if x.get("id") == po.get("id")), {})
    # the desk's suggestions are guesses: a person who turned down a plan that carried them ends them on this card
    # (audit #3: a wrong guess must never lock the card)
    oneri_kapali = bool(k.get("oneri_kapali"))
    if not oneri_kapali and onceki.get("durum") == "reddedildi":
        if any(r.get("suggested") for r in (onceki.get("yuk") or {}).get("baglantilar") or []):
            degistir(store, "kartlar", [], lambda L: kart_bul(L, wid).update(oneri_kapali=True))
            oneri_kapali = True
    rows: list[dict[str, Any]] = []
    # the person's contract, then whatever the agent adds, then what the desk proposes from the card's words and
    # connected services (#386), marked "suggested": the person may drop those rows and still approve
    for r in [*(k.get("baglantilar") or []), *plan_temiz(plan)]:
        if _satir(r) not in {_satir(x) for x in rows}:
            rows.append(r)
    for r in [] if oneri_kapali else mcp_agi.oner_kart(store, k)["connections"]:
        if _satir(r) not in {_satir(x) for x in rows}:
            rows.append({**r, "suggested": True})
    if not rows:
        return None
    sha = sha256_json([rows, mcp_agi.parmak(store, rows)])  # a changed profile, cap or monthly cap asks again
    me = str(actor.get("id") or "")
    tarif = mcp_agi.tarif_bul(store, sha, me, k)
    if po.get("tarif") and (tarif is None or tarif["id"] != po.get("id")):
        po = {}  # audit #4: the recipe was archived or changed: ask the person again instead of waiting forever
    if tarif is not None and not (po.get("sha") == sha and po.get("ajan") == actor.get("id")):
        bag = {"id": tarif["id"], "sha": sha, "ajan": actor.get("id"), "tarih": zaman(), "tarif": True}
        degistir(store, "kartlar", [], lambda L: kart_bul(L, wid).update(plan_onay=bag))
        mcp_agi.iz_yaz(store, actor, k["id"], "Ellipix", "approved_recipe", "ok", ozet=str(tarif.get("ad", "")))
        olay(store, actor, "plan_tarif", k["id"], f"approved recipe {tarif['id']}: no new approval")
        return {"approval_id": tarif["id"], "status": "approved", "connections": rows, "recipe": tarif["id"]}
    if po.get("tarif") and po.get("sha") == sha and po.get("ajan") == actor.get("id"):
        return {"approval_id": po["id"], "status": "approved", "connections": rows, "recipe": po["id"]}
    if po.get("sha") == sha and po.get("ajan") == actor.get("id"):
        o = onceki
        from pano_core import guvenlik  # noqa: PLC0415

        if guvenlik.onay_gecerli(store, o):  # what the person kept: a dropped suggestion is not in the approved rows
            kept = (o.get("yuk") or {}).get("baglantilar") or []
            return {"approval_id": po["id"], "status": "approved", "connections": kept}
        if o.get("durum") == "reddedildi":
            raise Hata(
                "SCOPE_DENIED",
                "The person turned this plan down; do not start the work with it.",
                data={"approval_id": po["id"], "person_note": {"untrusted_text": str(o.get("karar_notu", ""))[:300]}},
                fix_hint="Change the plan (fewer or other connections) and claim again, or ask with human_ask.",
            )
        raise _bekle(po["id"])
    ad = baglanti_adi(str(actor.get("id") or "")) or str(actor.get("id") or "")
    yuk = {
        "work_id": k["id"],
        "baglantilar": rows,
        "ajan": actor.get("id"),
        "profiller": mcp_agi.profiller(store, rows),
    }
    kart = plan_onay_karti(ad, str(k.get("baslik", "")), rows, yuk, k.get("proje") or None)
    oid = kart["id"]
    degistir(store, "onaylar_v2", [], lambda L: L.append(kart))
    bag = {"id": oid, "sha": sha, "ajan": actor.get("id"), "tarih": zaman()}
    degistir(store, "kartlar", [], lambda L: kart_bul(L, wid).update(plan_onay=bag))
    olay(store, actor, "plan_sor", k["id"], f"plan with {len(rows)} connections: waiting for the person")
    raise _bekle(oid)


def plan_onay_karti(ad: str, is_: str, rows: list[dict[str, str]], yuk: dict[str, Any], proje: Any) -> dict[str, Any]:
    """The Today card "<agent> wants to do this job with N connections: ..." (cards and queue jobs alike)."""
    from pano_core import mcp_agi  # noqa: PLC0415

    pro = yuk.get("profiller") or {}

    def izin(r: dict[str, str]) -> str:  # the connection's permission profile, and whether it covers this access
        p = pro.get(r["name"])
        if not p:
            return ""
        s = "; " + m("plan_profil", profil=mcp_agi.PROFIL_AD[p["profil"]])
        if p.get("tavan_kurus") is not None:  # #395: a work approval shows no amount; the cap lives in Connections
            s += "; " + m("plan_tavan")
        return s + ("" if p["yeter"] else "; " + m("plan_profil_yetmez"))

    def oneri(r: dict[str, Any]) -> str:
        return "; " + m("plan_onerildi") if r.get("suggested") else ""

    liste = ", ".join(
        f"{r['name']} ({m('plan_erisim_' + PLAN_ERISIM[r['access']])}{': ' + r['what'] if r['what'] else ''}"
        f"{izin(r)}{oneri(r)})"
        for r in rows
    )
    return {
        "id": yeni_id("apr", 10),
        "baslik": m("plan_onay_baslik", ad=ad, n=len(rows), is_=is_[:60]),
        "eylem": "plan",
        "yuk": yuk,
        "neden": m("plan_onay_neden", liste=liste),
        "durum": "bekliyor",
        "kim": "sahibi",
        "kimden": yuk.get("ajan"),
        "proje": proje,
        "tarih": zaman(),
    }


def _bekle(oid: str) -> Hata:
    return Hata(
        "PENDING",
        "The person must approve this plan on Today before the work starts.",
        data={"approval_id": oid},
        fix_hint="Tell the person a plan card waits on Today; claim again with the same plan after they approve.",
    )


# ---------------------------------------------------------------- live state and the checked badge (#292, item 9)
GORULME_SAAT = 24  # no contact for a day: "last seen", not "connected"


def canli(k: dict[str, Any] | None, temas: str | None, eski: bool) -> dict[str, Any]:
    """One live state per connection: bagli | gorulmedi | hata | kapali, with when it was last seen."""
    izin = {**VARSAYILAN_IZIN, **((k or {}).get("izin") or {})}
    sag = (k or {}).get("saglik") or {}
    if (k or {}).get("durum") == "kaldirildi" or (izin["oku"] == "kapali" and izin["yaz"] == "kapali"):
        durum = "kapali"
    elif eski or (sag.get("durum") == "kirmizi" and str(sag.get("tarih", "")) >= str(temas or "")):
        durum = "hata"  # a failed test after the last contact, or an entry that needs one repair
    elif temas:
        from datetime import datetime, timedelta  # noqa: PLC0415

        try:
            yeni = datetime.fromisoformat(str(temas).replace("Z", "+00:00")).replace(tzinfo=None) > (
                datetime.now() - timedelta(hours=GORULME_SAAT)
            )
        except ValueError:
            yeni = False
        durum = "bagli" if yeni else "gorulmedi"
    else:
        durum = "gorulmedi"
    return {"durum": durum, "son_gorulme": temas or None, "hata_asama": sag.get("asama") if durum == "hata" else None}


def dogrulama(k: dict[str, Any] | None, bilesen: dict[str, Any]) -> dict[str, Any]:
    """The "Checked" badge for one connection: only checks that really ran, each with what and when (#292).
    The connection test (4 stages) must have passed; the bridge's own package checks join when the package has them."""
    sag = (k or {}).get("saglik") or {}
    kontroller: dict[str, Any] = {}
    if sag.get("durum") == "yesil":
        kontroller["baglanti_testi"] = {"tarih": sag.get("tarih"), "asama": 4}
    if kontroller and bilesen.get("dogrulandi"):
        kontroller.update(bilesen.get("kontroller") or {})
    return {"dogrulandi": "baglanti_testi" in kontroller, "kontroller": kontroller}


def saglik_yaz(store: Any, ident: str, sonuc: str, asamalar: list[dict[str, Any]]) -> None:
    """The last "Test the connection" result, kept on the record (the live state and the badge read it)."""
    kirmizi = next((a.get("asama") for a in asamalar if a.get("durum") in ("kirmizi", "zaman")), None)

    def fn(D: dict[str, Any]) -> None:
        k = next((x for x in D.get("baglantilar") or [] if x.get("id") == ident), None)
        if k is not None:
            k["saglik"] = {"durum": sonuc, "tarih": zaman(), "asama": kirmizi}

    degistir(store, KAYIT, _bos(), fn)


ACTIVITY = "baglanti_hareket"  # owner 29 Oct: every gated tool call of a connection, so "Recent work" is never empty
ACTIVITY_KEEP = 20
ACTIVITY_SENTENCE = {"oku": "looked", "yaz": "changed", "dis": "outside"}


def _activity(store: Any, me: str, cls: str, ref: str) -> None:
    """One line per call (the same kind on the same thing within a minute is one line): when, what kind, on what."""
    now = zaman()

    def fn(D: dict[str, Any]) -> None:
        L = D.setdefault(me, [])
        last = L[-1] if L else {}
        if last.get("sinif") == cls and last.get("ref") == ref and str(last.get("tarih", ""))[:16] == now[:16]:
            last["tarih"] = now
            return
        L.append({"tarih": now, "sinif": cls, "ref": ref[:80]})
        del L[:-ACTIVITY_KEEP]

    try:
        degistir(store, ACTIVITY, {}, fn)
    except (OSError, ValueError):
        pass  # the gate answers anyway: a lost activity line never blocks a call


def son_isler(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/baglantilar/son?id=bag_x&n=5: what this connection did, as sentence codes + the card title (the
    screen writes the sentence; no tool name, no argument, no key ever shows)."""
    insan_sart(actor, "see a connection's recent work")
    ident = metin(req, "id", 3, 40)
    n = max(1, min(50, int(req.get("n") or 5)))
    basliklar = {str(x.get("id")): str(x.get("baslik", ""))[:120] for x in oku(store, "kartlar", [])}
    basliklar.update({str(p.get("id")): str(p.get("ad", ""))[:120] for p in oku(store, "projeler", []) or []})
    rows = [
        {"tarih": a.get("tarih"), "cumle": ACTIVITY_SENTENCE.get(str(a.get("sinif")), "looked"),
         "baslik": basliklar.get(str(a.get("ref")), "")}
        for a in reversed((oku(store, ACTIVITY, {}) or {}).get(ident) or [])
    ][:n]  # fmt: skip
    for e in reversed(oku(store, "calisma_gunlugu", [])):
        if (e.get("kim") or {}).get("id") != ident or e.get("tur") not in OLAY_CUMLE:
            continue
        rows.append(
            {"tarih": e.get("tarih"), "cumle": OLAY_CUMLE[e["tur"]], "baslik": basliklar.get(str(e.get("ref")), "")}
        )
        if len(rows) >= 2 * n:
            break
    named = {(str(r.get("tarih"))[:16], r["baslik"]) for r in rows if r["cumle"] not in ACTIVITY_SENTENCE.values()}
    rows = [
        r
        for r in rows
        if r["cumle"] not in ACTIVITY_SENTENCE.values() or (str(r.get("tarih"))[:16], r["baslik"]) not in named
    ]
    rows.sort(key=lambda r: str(r.get("tarih") or ""), reverse=True)  # the event says it better than the call
    return zarf({"id": ident, "isler": rows[:n]})


# ---------------------------------------------------------------- what a connection can change (J4, #478)
PAY_WORDS = re.compile(r"(^|_)(pay|payment|charge|purchase|buy|checkout|refund|transfer|invoice|order)(_|$)")
PUBLISH_WORDS = re.compile(r"(^|_)(publish|tweet|retweet|repost|post|like|follow|reply|quote)(_|$)")
EFFECT_ORDER = ("spends", "publishes", "sends", "writes", "unchecked", "reads")


def _tool_effect(a: dict[str, Any]) -> str:
    """One tool from the class the bring gate gave it (getir.sinif: its name, never the author's word). The class tells
    reading from writing from the person's own work; only the name tells paying from publishing from sending."""
    tool_class, name = str(a.get("sinif") or ""), str(a.get("ad") or "").replace("-", "_").lower()
    if tool_class == "oku":
        return "reads"
    if tool_class == "yaz":
        return "writes"
    if tool_class != "insan":
        return "unchecked"
    if PAY_WORDS.search(name):
        return "spends"
    if PUBLISH_WORDS.search(name):
        return "publishes"
    return "writes" if "delete" in name else "sends"


def _effects(codes: Any, asks: Any = ()) -> list[dict[str, Any]]:
    """Largest first. "reads" stands alone: it says "only reads", so it goes when anything bigger is there."""
    found = set(codes) or {"unchecked"}
    if found - {"reads"}:
        found.discard("reads")
    return [{"kod": c, **({"sor": True} if c in asks else {})} for c in EFFECT_ORDER if c in found]


def _record_effects(k: dict[str, Any]) -> list[dict[str, Any]]:
    tur = k.get("tur")
    # a model answers text: it reaches nothing, but the prompt leaves and the person's key bills
    if tur == "bulut_model":
        return _effects({"sends", "spends"})
    if tur == "yerel_model":
        return _effects({"reads"})
    levels = {**VARSAYILAN_IZIN, **(k.get("izin") or {})}
    codes = {"reads"} if levels["oku"] != "kapali" else set()
    codes |= {"writes"} if levels["yaz"] != "kapali" else set()
    codes |= {"sends"} if levels["dis"] != "kapali" else set()
    if not codes:  # everything off: it can change nothing, and "not looked at" would be a lie
        return []
    asks = {c for c, cls in (("writes", "yaz"), ("sends", "dis")) if levels[cls] == "sor"}
    # an agent app's own tools are not ours to list: paying and publishing are asked in every mode (#477), but not read
    return _effects(codes | {"unchecked"} if "sends" in codes else codes, asks)


def _usage(rows: list[dict[str, Any]], ids: set[str], names: dict[str, str]) -> dict[str, Any] | None:
    """From the run log only; a run the desk saw not calling the tool does not count. None: no line on the card."""
    used = [r for r in rows if str(r.get("kart")) in ids and r.get("kullanildi") is not False]
    if not used:
        return None
    jobs = list(dict.fromkeys(names.get(str(r.get("proje")), "") for r in reversed(used)))
    return {
        "n": len(used),
        "accepted": sum(1 for r in used if r.get("sonuc") == "tamam" and r.get("yazan") == "kisi"),
        "jobs": [j for j in jobs if j][:3],
    }


def effects(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/baglantilar/effects: per connection, agent app, brought tool and producer, what it can change and
    where it was really used. Never a star count: popularity is not trust (#478). Reads only."""
    from pano_core import getir, kosu, mcp_agi  # noqa: PLC0415 - they import this module's neighbours

    insan_sart(actor, "see what a connection can change")
    rows = kosu.gunluk(store)
    names = {str(p.get("id")): str(p.get("ad") or "") for p in oku(store, "projeler", [])}
    out: dict[str, dict[str, Any]] = {}

    def put(key: str, eff: list[dict[str, Any]], ids: set[str]) -> None:
        out[key] = {"effects": eff, "kullanim": _usage(rows, ids, names)}

    for k in kayitlar(store):
        put(str(k["id"]), _record_effects(k), {str(k["id"])})
    for r in oku(store, getir.KAYIT, []):
        rid, tools = str(r.get("id")), r.get("araclar")
        ids = {rid, str(r.get("catalog_card") or "")} - {""}
        open_ = [
            a for a in tools or [] if a.get("renk") != "kirmizi" and (r.get("durum") != "eklendi" or a.get("acik"))
        ]
        put(rid, _effects({_tool_effect(a) for a in open_}), ids)
        for a in open_:  # a producer slot runs one tool; what it makes lands in the project folder
            put(f"{rid}|{a.get('ad')}", _effects({_tool_effect(a), "writes"}), ids)
    for x in mcp_agi.kayitlar(store):
        kat = mcp_agi.KATALOG.get(str(x.get("katalog")), {})
        codes = {"writes"} if kat.get("uretim") else set()
        codes |= {"spends"} if kat.get("ucretli") else set()
        codes |= set() if kat.get("yerel") else {"sends"}
        ids = {str(x.get("id")), str(x.get("katalog") or "")} - {""}
        put(str(x.get("id")), _effects(codes), ids)
    return zarf({"baglantilar": out})


ROUTES = {
    ("GET", "/api/v2/baglantilar"): liste,
    ("POST", "/api/v2/baglantilar/ayar"): ayarla,
    ("GET", "/api/v2/baglantilar/kapi"): kapi,  # GET: one per tool call, outside the write limit
    ("GET", "/api/v2/baglantilar/son"): son_isler,
    ("GET", "/api/v2/baglantilar/effects"): effects,
}

__all__ = [
    "ROUTES",
    "canli",
    "dogrulama",
    "ide_esitle",
    "kayitlar",
    "plan_kapisi",
    "plan_onay_karti",
    "saglik_yaz",
    "secilebilir",
    "secilebilir_mi",
]
