"""Producer slots (#500, #502): "who makes the image?" is the person's choice, the agent only asks for the slot.

One record {yuvalar: {slot: [entries in order]}, tarayici: {site: yes}}. An entry is a connected service ({id}) or a
tool the person brought ({id, arac}). A slot never chosen takes the connected services that can do the work (this
computer first, then free, then paid). The door itself stays uretim.py: this file only says who is next. With no
producer at all: the agent hears "ask the person to connect" (uretim._uretici_yok); the recipe card comes last (#456).
"""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

from rota_shared import model_istemci

from pano_core import mcp_agi
from pano_core.kart import Hata, degistir, insan_sart, metin, oku, olay, zaman, zarf

KAYIT = "uretici_yuvalari"
LOOPBACK = frozenset({"127.0.0.1", "localhost", "::1"})
# slot -> its names in a plan row and the words of a brought tool that can fill it (name and description, tool's own)
YUVALAR: dict[str, dict[str, Any]] = {
    "gorsel": {
        "adlar": ("G\u00f6rsel", "image"),
        "soz": r"image|img|picture|photo|illustrat|txt2img|text.to.image|flux|diffusion|g[o\u00f6]rsel|resim",
    },
    "video": {"adlar": ("Video", "video"), "soz": r"video|text.to.video|img2vid|animation|klip"},
    "ses": {"adlar": ("Ses", "voice"), "soz": r"speech|tts|voice|narrat|seslendir"},
    "muzik": {"adlar": ("M\u00fczik", "music"), "soz": r"music|song|m[u\u00fc]zik|melody"},
    "3d": {"adlar": ("3D", "model3d"), "soz": r"\b3d\b|mesh|glb\b|text.to.3d"},
}
_AD = {a.casefold(): y for y, d in YUVALAR.items() for a in (y, *d["adlar"])}
# #502: the sites a person may open for their own account, only those whose traps we have walked and written down.
# The owner's own run on Gemini, 31 Oct (5 pictures): each trap below cost a retry there.
TARAYICI: dict[str, dict[str, Any]] = {
    "gemini.google.com": {
        "yuva": "gorsel",
        "adres": "https://gemini.google.com",
        "adimlar": [
            "Work in your own browser area: a separate profile, never the person's everyday browser. The person signs "
            "in there themselves. You never type, read or ask for a password. At a sign-in page or a captcha, stop and "
            "ask the person with human_ask.",
            "Open the address, start a new chat, ask for the picture with the prompt in this answer. Make one picture "
            "for this job, nothing else on the account.",
            "The picture's buttons appear only while the mouse is over it: move the mouse over the picture first, then "
            "use its download button.",
            "A click on the picture itself opens the edit screen. If that screen opens, close it and go back to the "
            "chat; change nothing there.",
            "The download button gives the full picture (2752x1536 for a wide one on the owner's run). Never a "
            "screenshot and never the small preview: the desk refuses a small file.",
            "Save the download under the save_as name in the project folder, then call production_status with the job "
            "id. It tells you if the file is wrong.",
            "If the site says the allowance is used up, or asks for payment or a new account: stop, click nothing, and "
            "ask the person with human_ask.",
            "If you have no browser, start the job again with input.no_browser true: the next producer takes it.",
        ],
    },
}


def yuva_adi(ad: str) -> str:
    """The slot a request names (its own id or one of its names), or "" when it names a service."""
    return _AD.get(str(ad).casefold(), "")


def _kayit(store: Any) -> dict[str, Any]:
    d = oku(store, KAYIT, {})
    return d if isinstance(d, dict) else {}


def _uretici_servisler(store: Any) -> list[dict[str, Any]]:
    return [
        x
        for x in mcp_agi.kayitlar(store)
        if x.get("durum", "bagli") == "bagli" and mcp_agi.KATALOG.get(str(x.get("katalog")), {}).get("uretim")
    ]


def _getirilen(store: Any, rid: str) -> dict[str, Any] | None:
    from pano_core import getir  # noqa: PLC0415 - getir imports ajanlar, which imports kart

    return next((r for r in oku(store, getir.KAYIT, []) if r.get("id") == rid and r.get("durum") == "eklendi"), None)


def _coz(store: Any, gir: dict[str, Any]) -> dict[str, Any] | None:
    """An entry as the chain runs it, or None when it is no longer connected or allowed."""
    rid = str(gir.get("id") or "")
    if rid.startswith("tarayici:"):
        site = rid.split(":", 1)[1]
        return {"tur": "tarayici", "id": rid, "ad": site} if tarayici_acik(store, site) else None
    if gir.get("arac"):
        r = _getirilen(store, rid)
        a = next((t for t in (r or {}).get("araclar") or [] if t.get("ad") == gir["arac"]), None)
        if r is None or a is None or not a.get("acik") or a.get("renk") == "kirmizi":
            return None
        return {"tur": "mcp", "id": rid, "arac": a["ad"], "ad": r["ad"]}
    x = next((s for s in _uretici_servisler(store) if s.get("id") == rid), None)
    return {"tur": "servis", "id": rid, "ad": x.get("ad")} if x else None


def _kendiliginden(store: Any, yuva: str) -> list[dict[str, Any]]:
    uyan = [x for x in _uretici_servisler(store) if yuva in mcp_agi.KATALOG[x["katalog"]].get("yetenek", ())]
    uyan.sort(key=lambda r: (not mcp_agi.KATALOG[r["katalog"]].get("yerel"), mcp_agi.KATALOG[r["katalog"]]["ucretli"]))
    return [{"tur": "servis", "id": x["id"], "ad": x.get("ad")} for x in uyan]


def _sira(store: Any, yuva: str) -> list[dict[str, Any]]:
    """The order to add to: a slot never chosen starts from what already serves it, or adding would drop those."""
    secilen = (_kayit(store).get("yuvalar") or {}).get(yuva)
    return secilen if secilen is not None else [{"id": g["id"]} for g in _kendiliginden(store, yuva)]


def zincir(store: Any, yuva: str) -> list[dict[str, Any]]:
    """Who makes this slot's work, in order: the person's own list, else what is connected and able."""
    secilen = (_kayit(store).get("yuvalar") or {}).get(yuva)
    if secilen is None:
        return _kendiliginden(store, yuva)
    return [g for g in (_coz(store, e) for e in secilen) if g]  # an emptied slot stays empty: the person took them out


def kapsayan_adlar(store: Any, x: dict[str, Any]) -> set[str]:
    """The names in an approved plan row that cover this service (lowercase): its own, the slot's, and any producer in
    the same slot. The person put them side by side, so a plan that names one lets the chain use the next; the money
    door still asks for each service on its own."""
    ad = str(x.get("ad", "")).casefold()
    out = {ad}
    for yuva, d in YUVALAR.items():
        adlar = {str(g.get("ad", "")).casefold() for g in zincir(store, yuva)}
        if ad in adlar:
            out |= adlar | {a.casefold() for a in (yuva, *d["adlar"])}
    return out


def bagla_ipucu(yuva: str) -> list[dict[str, Any]]:
    """What can fill this slot from the catalog, this computer first. Names only; a person connects."""
    out = [
        {"katalog": k, "ad": d["ad"], "local": bool(d.get("yerel")), "paid": bool(d["ucretli"])}
        for k, d in mcp_agi.KATALOG.items()
        if d.get("uretim") and yuva in d.get("yetenek", ())
    ]
    return sorted(out, key=lambda r: (not r["local"], r["paid"]))


def mcp_onerileri(store: Any, yuva: str) -> list[dict[str, Any]]:
    """Tools the person brought whose own words say they can fill this slot. A suggestion: the person approves it."""
    from pano_core import getir  # noqa: PLC0415 - getir imports ajanlar, which imports kart

    desen = re.compile(YUVALAR[yuva]["soz"], re.I)
    return [
        {"id": r["id"], "ad": r["ad"], "arac": a["ad"]}
        for r in oku(store, getir.KAYIT, [])
        if r.get("durum") == "eklendi" and r.get("tur") == "mcp"
        for a in r.get("araclar") or []
        if a.get("renk") != "kirmizi"
        and a.get("sinif") != "oku"
        and desen.search(str(a.get("ad", "")) + " " + str(a.get("aciklama", "")))
    ]


def mcp_argumanlari(store: Any, gir: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
    """Our one request in the argument names this tool declares; a tool that declared none gets "prompt"."""
    r = _getirilen(store, gir["id"]) or {}
    a = next((t for t in r.get("araclar") or [] if t.get("ad") == gir["arac"]), {})
    alan = [str(x) for x in a.get("alanlar") or []]
    ana = next((x for x in ("prompt", "text", "description", "input", "query") if x in alan), "prompt")
    out = {ana: g["prompt"]}
    if g["oran"] and "aspect_ratio" in alan:
        out["aspect_ratio"] = g["oran"]
    if g["negatif"] and "negative_prompt" in alan:
        out["negative_prompt"] = g["negatif"]
    return out


# ---------------------------------------------------------------- the person's page
def liste(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/producers: each slot, who fills it and their last result, what can be connected. No key, no path."""
    from pano_core import uretim  # noqa: PLC0415 - uretim imports this module

    insan_sart(actor, "see producers")
    son = uretim.son_isler(store)
    secilen = _kayit(store).get("yuvalar") or {}

    def satir(g: dict[str, Any]) -> dict[str, Any]:
        j = son.get(f"{g['id']}|{g.get('arac') or ''}") or {}
        return {
            "id": g["id"],
            "ad": g["ad"],
            **({"arac": g["arac"]} if g.get("arac") else {}),
            "son": {a: j[a] for a in ("id", "durum", "red", "tarih") if a in j} | {"dosya_var": bool(j.get("dosya"))},
        }

    return zarf(
        {
            "yuvalar": [
                {
                    "id": y,
                    "secili": y in secilen,
                    "ureticiler": [satir(g) for g in zincir(store, y)],
                    "bagla": _katalog_satirlari(store, y),
                    "kendi": mcp_onerileri(store, y),
                    "tarayici": [
                        {"site": s, "acik": tarayici_acik(store, s)} for s, d in TARAYICI.items() if d["yuva"] == y
                    ],
                }
                for y in YUVALAR
            ],
        }
    )


def _katalog_satirlari(store: Any, yuva: str) -> list[dict[str, Any]]:
    bagli = {x.get("katalog") for x in mcp_agi.kayitlar(store)}
    return [
        {
            "katalog": b["katalog"],
            "ad": b["ad"],
            "ucretli": b["paid"],
            "yerel": b["local"],
            "bagli": b["katalog"] in bagli,
            "uc_ister": bool(mcp_agi.KATALOG[b["katalog"]].get("uc_ister")),
            "model_ister": bool(mcp_agi.KATALOG[b["katalog"]].get("model_ister")),
        }
        for b in bagla_ipucu(yuva)
    ]


def _yuva(req: dict[str, Any]) -> str:
    y = str(req.get("yuva") or "")
    if y not in YUVALAR:
        raise Hata("INVALID_INPUT", f"yuva must be one of {', '.join(YUVALAR)}.", field="yuva")
    return y


def _kaydet_sira(store: Any, yuva: str, sira: list[dict[str, Any]]) -> None:
    def fn(D: dict[str, Any]) -> None:
        D.setdefault("yuvalar", {})[yuva] = sira

    degistir(store, KAYIT, {}, fn)
    if sira:
        secim_kartini_kapat(store, yuva)


def secim_kartini_kapat(store: Any, yuva: str) -> None:
    """The plan answer "I will choose the maker" opened a person's card; the choice itself closes it (row 8)."""

    def fn(L: list[dict[str, Any]]) -> None:
        for c in L:
            if c.get("uretici_secimi") == yuva and c.get("durum") != "bitti":
                c["durum"] = "bitti"
                c["bitis"] = {"neden": "uretici_secildi", "tarih": zaman()}

    degistir(store, "kartlar", [], fn)


def yuva_ayarla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/producers/slot {yuva, sira: [{id, arac?}]}: who fills a slot and in which order. Only a person; a
    tool of theirs goes on here (it stays subject to its own gate, a red one never opens)."""
    from pano_core import getir  # noqa: PLC0415 - getir imports ajanlar, which imports kart

    insan_sart(actor, "choose who makes the work")
    yuva = _yuva(req)
    sira = req.get("sira")
    if not isinstance(sira, list) or len(sira) > 12:
        raise Hata("INVALID_INPUT", "sira must be a list of at most 12 producers.", field="sira")
    temiz = []
    for e in sira:
        gir = {"id": str((e or {}).get("id") or "")[:60]} if isinstance(e, dict) else {"id": ""}
        if isinstance(e, dict) and e.get("arac"):
            gir["arac"] = str(e["arac"])[:60]
            getir.arac_ayarla(store, actor, {"id": gir["id"], "arac": gir["arac"], "acik": True})
        if _coz(store, gir) is None:
            raise Hata("NOT_FOUND", f"{gir['id']} is not connected.", field="sira")
        temiz.append(gir)
    _kaydet_sira(store, yuva, temiz)
    olay(store, actor, "uretici_yuva", yuva, f"{yuva}: {len(temiz)} producers")
    return liste(store, actor, {})


def bagla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/producers/connect {katalog, yuva, anahtar?, uc?, model?, tavan_kurus?, birim_kurus?}: connect a
    service and put it at the end of the slot. The key goes to the keychain (mcp_agi.ekle); its permission follows what
    the person pressed: a paid one may spend, and with no cap every job still asks them once (uretim._tek_onay)."""
    insan_sart(actor, "connect a producer")
    yuva, kat = _yuva(req), str(req.get("katalog") or "")
    d = mcp_agi.KATALOG.get(kat) or {}
    if not d.get("uretim") or yuva not in d.get("yetenek", ()):
        raise Hata("INVALID_INPUT", "This service cannot fill that slot.", field="katalog")
    uc = str(req.get("uc") or "").strip()
    host = urlparse(uc).hostname
    key = str(req.get("anahtar") or "").strip()
    if d.get("uc_ister") and not uc:
        raise Hata("INVALID_INPUT", "This service needs an address.", field="uc")
    if uc:
        try:
            model_istemci.adres_kapisi(uc)
        except ValueError as e:
            raise Hata("INVALID_INPUT", str(e), field="uc") from None
    if key and uc.startswith("http://") and host not in LOOPBACK:
        raise Hata("INVALID_INPUT", "A key is only sent over https, or to this computer.", field="uc")
    yerelde = bool(d.get("uc_ister")) and host in LOOPBACK
    var = next((x for x in mcp_agi.kayitlar(store) if x.get("katalog") == kat), None)
    if d["ucretli"] and not d.get("uc_ister") and not key and not (var or {}).get("anahtar_var"):
        raise Hata("INVALID_INPUT", "This service needs your key.", field="anahtar")
    model = str(req.get("model") or "").strip()[:120]
    if d.get("model_ister") and not model and not (var or {}).get("model"):
        raise Hata("INVALID_INPUT", "This service needs a model name.", field="model")
    govde = {
        "katalog": kat,
        "profil": "harca" if d["ucretli"] and not yerelde else "yaz",
        **{a: req[a] for a in ("tavan_kurus", "birim_kurus") if a in req},
        **({"uc": uc} if uc else {}),
        **({"anahtar": key} if key else {}),
    }
    x = mcp_agi.ekle(store, actor, govde)["data"]
    if model:

        def fn(L: list[dict[str, Any]]) -> None:
            next(r for r in L if r.get("id") == x["id"])["model"] = model

        degistir(store, mcp_agi.KAYIT, [], fn)
    sira = _sira(store, yuva)
    if not any(e.get("id") == x["id"] and not e.get("arac") for e in sira):
        _kaydet_sira(store, yuva, [*sira, {"id": x["id"]}])
    olay(store, actor, "uretici_bagla", x["id"], f"{kat} in {yuva}")
    return liste(store, actor, {})


# ---------------------------------------------------------------- #502: the person's own account in a browser
def tarayici_acik(store: Any, site: str) -> bool:
    return (_kayit(store).get("tarayici") or {}).get(site, {}).get("acik") is True


def tarayici(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/producers/browser-session {site, acik, risk_okundu}: closed by default, one written yes per site.
    Open, it joins the end of its slot's order; closed, it leaves it. The agent works it (uretim._tarayici_is)."""
    insan_sart(actor, "open a browser path")
    site = metin(req, "site", 3, 80).casefold()
    if site not in TARAYICI:
        raise Hata("INVALID_INPUT", f"site must be one of {', '.join(TARAYICI)}.", field="site")
    acik = req.get("acik") is True
    if acik and req.get("risk_okundu") is not True:
        raise Hata("INVALID_INPUT", "The person must read the account risk first.", field="risk_okundu")

    yuva, rid = TARAYICI[site]["yuva"], f"tarayici:{site}"
    sira = [e for e in _sira(store, yuva) if e.get("id") != rid]

    def fn(D: dict[str, Any]) -> None:
        D.setdefault("tarayici", {})[site] = {"acik": acik, "tarih": zaman()}
        D.setdefault("yuvalar", {})[yuva] = [*sira, {"id": rid}] if acik else sira

    degistir(store, KAYIT, {}, fn)
    olay(store, actor, "uretici_tarayici", site, "open" if acik else "closed")
    return liste(store, actor, {})


# ---------------------------------------------------------------- side by side: the person's pick teaches the order
def sec(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/producers/pick {yuva, id, arac?, rakip: [names]}: two producers made the same request, the
    person liked this one. It goes first in the slot, so the next card names it, and the pick stays on record."""
    insan_sart(actor, "pick a producer")
    yuva = _yuva(req)
    gir = {"id": str(req.get("id") or "")[:60], **({"arac": str(req["arac"])[:60]} if req.get("arac") else {})}
    if _coz(store, gir) is None:
        raise Hata("NOT_FOUND", f"{gir['id']} is not connected.", field="id")
    rakip = [str(r)[:60] for r in req.get("rakip") or []][:4] if isinstance(req.get("rakip"), list) else []
    sira = [gir, *[e for e in _sira(store, yuva) if (e.get("id"), e.get("arac")) != (gir["id"], gir.get("arac"))]]

    def fn(D: dict[str, Any]) -> None:
        D.setdefault("yuvalar", {})[yuva] = sira
        D["secimler"] = [*(D.get("secimler") or []), {"yuva": yuva, **gir, "rakip": rakip, "tarih": zaman()}][-200:]

    degistir(store, KAYIT, {}, fn)
    olay(store, actor, "uretici_secim", gir["id"], f"{yuva}: picked over {', '.join(rakip) or 'none'}")
    return liste(store, actor, {})


ROUTES = {
    ("GET", "/api/v2/producers"): liste,
    ("POST", "/api/v2/producers/slot"): yuva_ayarla,
    ("POST", "/api/v2/producers/connect"): bagla,
    ("POST", "/api/v2/producers/browser-session"): tarayici,
    ("POST", "/api/v2/producers/pick"): sec,
}
