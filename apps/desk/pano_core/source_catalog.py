"""Sources in two layers (Knowledge > Sources) and the agent's capability search.

- The Ellipix catalog: the shipped capability cards (packages/yetenek/kartlar.json, read through plan.YETENEK_YOL).
  Read only; a card's kind is normalised on read (MCP/mcp, "acik kaynak"/acik_kaynak), the file is never rewritten.
  "verified" is only what was really checked: the repo host was read for the card (son_push known, #292).
- The person's own: their depo list, the cards getir made from what they brought, and catalog cards they took
  (MINE: {card id: {durum, notlar, etiketler, eski_id, projeler, tarih}}), so a catalog card is never copied.

GET  ROUTE                 -> {katalog: [...], benim: [...]} for the face (a person)
GET  SEARCH ?q&asama&tur&ucretsiz&limit -> capability_search: cards from both layers, best first (read only, agents too)
POST GETIR {yol}           -> old sources in: a record whose link is a catalog card's becomes the person's note on that
                              card, the rest personal sources; the same run twice adds nothing; the file is only read
POST ADD {id, proje?}     -> a catalog card into the person's own (and onto a project)
POST PROPOSE {work_id, card, why, step} -> connection_propose (an agent): ONE question in the person's inbox (sorular)
                              "connect this tool?" with Connect / Not needed; the same card on the same project is never
                              asked twice. The answer wakes the agent (uyandirici: liste sorular + cevap). Connecting
                              itself is the person's click through the bring-your-own gate (getir.incele, human only).
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from datetime import date
from typing import Any

from rota_shared import yetenek

from pano_core import getir
from pano_core.kart import Hata, degistir, m, oku, olay
from pano_core.kart import adim as sonraki
from pano_core.kart import zarf as kzarf

ROUTE = "/api/v2/source-catalog"
SEARCH = "/api/v2/capability-search"
GETIR = "/api/v2/source-catalog/import"
ADD = "/api/v2/source-catalog/add"
PROPOSE = "/api/v2/connection-propose"  # an engine route (getir.ROUTES), not mounted here
ROUTES = (ROUTE, SEARCH, GETIR, ADD)
TOOL_KINDS = ("mcp", "api", "acik_kaynak", "site", "model", "beceri")  # kinds that can do a step (not notes/lists)
NPM = re.compile(r"^https?://(www\.)?npmjs\.com/package/((@[\w.-]+/)?[\w.-]+)/?$", re.I)
PYPI = re.compile(r"^https?://pypi\.org/project/([\w.-]+)/?$", re.I)
REMOTE_MCP = re.compile(r"^https://[^/]+/(.*/)?(mcp|sse)(/v\d+)?/?$", re.I)  # a remote MCP endpoint (".../mcp")
MINE = "katalog_benim"
EN_COK = 50
MAX_RECORDS = 20000
FREE_WORDS = re.compile(r"\b(ucretsiz|bedava|free)\b")
Read = Callable[[str, Any], Any]
Write = Callable[[str, Any], None]


def tur(ham: Any) -> str:
    """One kind word for a card's free-text kind: mcp, beceri, api, acik_kaynak, site, model, ajan, liste or diger."""
    t = yetenek.anahtar(str(ham or "")).replace("_", " ")
    for ad, rx in (
        ("mcp", r"\bmcp\b"),
        ("beceri", r"\b(beceri|skill)"),
        ("api", r"\b(api|sdk)\b"),
        ("acik_kaynak", r"\b(acik kaynak|kutuphane|open source|library)"),
        ("site", r"\b(site|platform|uygulama|arac|app|bot)"),
        ("model", r"\bmodel\b"),
        ("ajan", r"\bajan\b"),
        ("liste", r"\b(liste|dokuman)"),
    ):
        if re.search(rx, t):
            return ad
    return "diger"


def kurulum(k: dict[str, Any]) -> str:
    """The one line a person gives their agent app to install a skill card (a code-host repo only)."""
    g = getir.GH.match(str(k.get("link") or ""))
    return f"npx skills add {g.group(2)}/{g.group(3)}" if g and tur(k.get("tur")) == "beceri" else ""


def calistir(k: dict[str, Any]) -> dict[str, Any]:
    """How a card can be started from one click: {komut: [...]} (an npm or PyPI package), {uc: url} (a remote MCP
    address) or {} when nothing can be derived (then the person starts it first, by the card's how-to line).
    Read from the card's own npm / pypi field when it has one, else from its link; kartlar.json is never rewritten."""
    link = str(k.get("link") or "").strip()
    komut = k.get("komut")
    if isinstance(komut, list) and komut and all(isinstance(x, str) and x for x in komut):  # the card's own start line
        return {"komut": list(komut)}
    npm = str(k.get("npm") or "") or (NPM.match(link).group(2) if NPM.match(link) else "")
    if npm and re.fullmatch(r"(@[\w.-]+/)?[\w.-]+", npm):
        return {"komut": ["npx", "-y", npm]}
    py = str(k.get("pypi") or "") or (PYPI.match(link).group(1) if PYPI.match(link) else "")
    if py and re.fullmatch(r"[\w.-]+", py):
        return {"komut": ["uvx", py]}
    if REMOTE_MCP.match(link) and not getir.GH.match(link):
        return {"uc": link}
    return {}


def ucret(free: Any) -> str:
    """free / paid / not_checked (the face says "bakilmadi"): null is never read as free or paid."""
    return "free" if free is True else "paid" if free is False else "not_checked"


def _evidence(k: dict[str, Any]) -> str | None:
    return {3: "A", 2: "B", 1: "C"}.get(yetenek.kanit_derecesi(k))


def _catalog_card(k: dict[str, Any], benim: dict[str, Any]) -> dict[str, Any]:
    b = benim.get(str(k.get("id")))
    return {
        "id": str(k.get("id")),
        "name": str(k.get("ad") or ""),
        "kind": tur(k.get("tur")),
        "link": str(k.get("link") or ""),
        "how_to_connect": str(k.get("baglanti") or ""),
        "install": kurulum(k),
        "input": str(k.get("girdi") or ""),
        "what_for": str(k.get("cikti") or ""),
        "stages": list(k.get("asamalar") or []),
        "tags": [str(x) for x in k.get("etiketler") or []],
        "licence": k.get("lisans"),
        "free": k.get("ucretsiz"),
        "free_status": ucret(k.get("ucretsiz")),
        "run": calistir(k),
        "evidence": _evidence(k),
        "evidence_note": str(k.get("kanit") or ""),
        # #292: only a check that was done; the repo host answered (last push known), nothing else is claimed
        "verified": bool(k.get("son_push")),
        "verified_what": f"repo host read, last push {k.get('son_push')}" if k.get("son_push") else "",
        "copy_ok": not k.get("yalniz_baglan") and not k.get("kopyalanmaz"),
        "quality_gate": bool(k.get("kalite_kapisi")),
        "layer": "catalog",
        "mine": b is not None,
        "status": (b or {}).get("durum"),
        "notes": list((b or {}).get("notlar") or []),
        "projects": list((b or {}).get("projeler") or []),
    }


def _person_card(d: dict[str, Any]) -> dict[str, Any]:
    notlar = [str(d["not"])] if d.get("not") else []
    notlar += [str(n.get("metin") if isinstance(n, dict) else n) for n in d.get("notlar") or []]
    return {
        "id": str(d.get("id") or ""),
        "name": str(d.get("ad") or ""),
        "kind": tur(d.get("tur") or d.get("kategori")),
        "link": str(d.get("link") or ""),
        "how_to_connect": str(d.get("baglanti") or ""),
        "install": "",
        "input": "",
        "what_for": str(d.get("ne_icin") or d.get("cikti") or ""),
        "stages": list(d.get("asamalar") or []),
        "tags": [str(x) for x in d.get("etiketler") or []],
        "licence": d.get("lisans"),
        "free": d.get("ucretsiz"),
        "free_status": ucret(d.get("ucretsiz")),
        "run": {},
        "evidence": None,
        "evidence_note": str(d.get("kanit") or ""),
        "verified": False,
        "verified_what": "",
        "copy_ok": not d.get("yalniz_baglan"),
        "layer": "mine",
        "mine": True,
        "status": d.get("durum"),
        "notes": notlar,
        "projects": [p for p in str(d.get("proje") or "").split(",") if p],
        "category": str(d.get("kategori") or ""),
    }


def katalog(read: Read) -> list[dict[str, Any]]:
    from pano_core import plan  # noqa: PLC0415 - the map's path and its cache live there

    benim = read(MINE, {}) or {}
    kartlar = plan._kartlar_diskten(str(plan.YETENEK_YOL))
    return [_catalog_card(k, benim) for k in kartlar if not k.get("arsivli") and not k.get("lisans_bozuk")]


def benimkiler(read: Read) -> list[dict[str, Any]]:
    depo = [_person_card(d) for d in read("depo", []) or [] if isinstance(d, dict) and d.get("durum") != "arsiv"]
    incoming = [
        {**_person_card({**getir.kart(r), "durum": "kurulu"}), "what_for": getir.kart(r)["cikti"]}
        for r in read(getir.KAYIT, []) or []
        if isinstance(r, dict) and r.get("durum") == "eklendi"
    ]
    return depo + incoming


def ara(
    read: Read,
    q: str,
    asama: str = "",
    kind: str = "",
    ucretsiz: bool = False,
    limit: int = 10,
    ogrenme: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """capability_search: both layers, a whole-word (stemmed) match on name, tags and text, best first. ogrenme: what
    the run log taught (kosu.ogren); among cards matching as well, the one that worked goes first and says so (K12)."""
    ogrenme = ogrenme or {}
    sorgu = yetenek.anahtar(q)
    # "free" among the words or free_only puts the cards known free first and the unchecked ones last ("bakilmadi");
    # free_only hides only the cards known paid (303 of 540 cards were never checked: hiding them hid most tools)
    free_first = ucretsiz or bool(FREE_WORDS.search(sorgu))
    sorgu = FREE_WORDS.sub(" ", sorgu)
    kok = {w for w in yetenek.kokler(sorgu) if len(w) >= 2}
    kat = katalog(read)
    pool = benimkiler(read) + kat  # a taken catalog card is one card, marked mine (never a copy in depo)
    skor = []
    for k in pool:
        if (
            (asama and asama not in k["stages"])
            or (kind and k["kind"] != tur(kind))
            or (ucretsiz and k["free"] is False)
        ):
            continue
        ad, etk = yetenek.kokler(k["name"]), yetenek.kokler(" ".join(k["tags"]))
        govde = yetenek.kokler(" ".join([k["what_for"], k["input"], k["how_to_connect"], k.get("category", "")]))
        tut = kok & (ad | etk | govde)
        if kok and not tut:
            continue
        p = 3 * len(kok & ad) + 2 * len(kok & etk) + len(kok & govde)
        p += float((ogrenme.get(k["id"]) or {}).get("ayar") or 0)
        skor.append(
            (
                free_first and k["free"] is None,
                -len(tut),
                free_first and k["free"] is not True,
                -p,
                not k["mine"],
                -yetenek.KANIT.get(k["evidence"] or "", 0),
                k["free"] is not True,
                k,
            )
        )
    skor.sort(key=lambda t: t[:7])
    sonuc = [t[-1] for t in skor[: max(1, min(EN_COK, limit))]]
    sonuc = [
        {**k, "past_runs": {"runs": o["n"], "worked": o["basarili"]}} if (o := ogrenme.get(k["id"])) else k
        for k in sonuc
    ]
    return {"query": q, "free_only": ucretsiz, "count": len(skor), "cards": sonuc}


def _old_file(yol: str) -> str:
    """The old depo.json: the file itself, or inside the chosen work folder (the folder import's places)."""
    y = os.path.realpath(os.path.expanduser(yol.strip().strip('"')))
    for c in (y, os.path.join(y, "pano", "veri", "depo.json"), os.path.join(y, "veri", "depo.json")):
        if os.path.isfile(c):
            return c
    c = os.path.join(y, "depo.json")
    if os.path.isfile(c):
        return c
    raise ValueError("depo.json was not found there; pick the old work folder or the file itself.")


def import_old(read: Read, write: Write, yol: str, catalog_cards: list[dict[str, Any]]) -> dict[str, Any]:
    """Old sources in (read only): N matched catalog cards, M added, K skipped. Running it twice adds nothing."""
    dosya = _old_file(yol)
    with open(dosya, "rb") as f:  # read only, never written
        kayitlar = json.loads(f.read().decode("utf-8-sig"))
    if isinstance(kayitlar, dict):
        kayitlar = kayitlar.get("depo") or []
    if not isinstance(kayitlar, list):
        raise ValueError("depo.json holds no list of sources.")
    link_to_card = {getir._anahtar(k["link"]): k["id"] for k in catalog_cards if k.get("link")}
    benim = dict(read(MINE, {}) or {})
    depo = list(read("depo", []) or [])
    old_ids = {str(d.get("eski_id") or "") for d in depo} | {str(b.get("eski_id") or "") for b in benim.values()}
    linkler = {getir._anahtar(str(d.get("link") or "")) for d in depo if d.get("link")}
    adlar = {yetenek.anahtar(str(d.get("ad") or "")) for d in depo if not d.get("link")}
    idler = {str(d.get("id")) for d in depo}
    bugun = date.today().isoformat()
    n = m = k = 0
    for r in kayitlar[:MAX_RECORDS]:
        if not isinstance(r, dict) or not str(r.get("ad") or "").strip():
            k += 1
            continue
        eid, link = str(r.get("id") or ""), getir._anahtar(str(r.get("link") or ""))
        if eid and eid in old_ids:
            k += 1
            continue
        kid = link_to_card.get(link) if link else None
        if kid:
            if kid in benim:
                k += 1
                continue
            notlar = [str(r["not"])] if r.get("not") else []
            notlar += [str(x.get("metin") if isinstance(x, dict) else x) for x in r.get("notlar") or []]
            benim[kid] = {
                "durum": r.get("durum"),
                "notlar": notlar,
                "etiketler": list(r.get("etiketler") or []),
                "eski_id": eid,
                "projeler": [],
                "tarih": bugun,
            }
            old_ids.add(eid)
            n += 1
            continue
        if (link and link in linkler) or (not link and yetenek.anahtar(str(r["ad"])) in adlar):
            k += 1
            continue
        yeni = {x: v for x, v in r.items() if x not in ("proje", "proje_ek")}
        if r.get("proje"):
            yeni["eski_proje"] = r["proje"]  # an old desk's project ids mean nothing here
        yeni["id"] = eid if eid and eid not in idler else getir.yeni_id("d", 8)
        yeni.update({"eski_id": eid, "aktarildi": bugun})
        depo.append(yeni)
        idler.add(yeni["id"])
        old_ids.add(eid)
        linkler.add(link) if link else adlar.add(yetenek.anahtar(str(r["ad"])))
        m += 1
    if n:
        write(MINE, benim)
    if m:
        write("depo", depo)
    return {"matched": n, "eklenen": m, "atlanan": k, "toplam": len(kayitlar), "dosya": dosya}


def ekle(read: Read, write: Write, kid: str, proje: str = "") -> dict[str, Any]:
    if not any(k["id"] == kid for k in katalog(read)):
        raise ValueError("No catalog card with that id.")
    benim = dict(read(MINE, {}) or {})
    b = dict(benim.get(kid) or {"durum": "aday", "notlar": [], "etiketler": [], "eski_id": "", "projeler": []})
    b.setdefault("tarih", date.today().isoformat())
    if proje:
        if not any(isinstance(p, dict) and p.get("id") == proje for p in read("projeler", []) or []):
            raise ValueError("No project with that id.")
        b["projeler"] = sorted({*b.get("projeler", []), proje})
    benim[kid] = b
    write(MINE, benim)
    return {"id": kid, "projeler": b["projeler"]}


def bagli(read: Read) -> set[str]:
    """Catalog card ids that are connected here: brought in through the gate from that card (getir record
    catalog_card, added) or marked installed by the person (their own status kurulu)."""
    incoming = {
        str(r.get("catalog_card") or r.get("katalog_kart"))
        for r in read(getir.KAYIT, []) or []
        if isinstance(r, dict) and r.get("durum") == "eklendi" and (r.get("catalog_card") or r.get("katalog_kart"))
    }
    return incoming | {
        kid for kid, b in (read(MINE, {}) or {}).items() if isinstance(b, dict) and b.get("durum") == "kurulu"
    }


# What a step needs, as capability categories (owner 28 Oct: a brief step got "Blender Studio", a cut step a voice
# recorder: shared words are not a match). A card is in a category by its own name, its non-shelf tags and its
# what_for line; a step by its price id (the template), its pack stage, or its own words on a making step.
# shortcut: categories are word patterns on the card text (no meaning), so a card worded far from them is never
# picked; upgrade when catalog cards carry a category field of their own.
CATEGORY = {
    "video": r"\byz-video\b|\bkling\b|\bseedance\b|\bveo ?3?\b|\brunway\b|\bhiggsfield\b|\bsora\b|\bhailuo\b|\bltx|"
    r"\bwan ?2|text.to.video|image.to.video|video (uretim|uretir|uretici|modeli)|\b[it]2v\b",
    "gorsel": r"\bgorsel-uretim\b|\bflux\b|\bcomfyui\b|\bmidjourney\b|\bsdxl\b|nano.?banana|text.to.image|\bimagen\b|"
    r"\bideogram\b|gorsel (uretim|uretir|uretici|modeli)",
    "ses": r"\btts\b|seslendirme|ses klonlama|\belevenlabs\b|text.to.speech|\bdublaj\b|ses uret",
    "muzik": r"\bsuno\b|\budio\b|ace-step|muzik (uretir|uretim|uretici|modeli|kutuphanesi)|"
    r"telifsiz muzik|lisansli muzik|"
    r"\bmusicgen\b|stable audio|royalty.free music|\bpixabay\b|sarki uret",
    "kurgu": r"\bmontaj\b|\bffmpeg\b|\bcapcut\b|\bdavinci\b|after effects|\bremotion\b|\bhyperframes\b|\bopencut\b|"
    r"video (edit|kurgu)|(kurgu|edit) (araci|editoru|programi)|zaman cizelgesi|zaman cizgili",
    "transkript": r"\btranskript|\bwhisper|speech.to.text|\bstt\b",
    "arastirma": r"\bscrape|\bcrawl|firecrawl|crawl4ai|yt-dlp|hizli tarama|sayfa okuyucu",
    "tablo": r"\bexcel\b|\bsheets\b|\bcsv\b|spreadsheet|elektronik tablo",
    "web": r"\blanding\b|web sitesi|\bfrontend\b|\bwebsite\b",
    "pazarlama": r"\bmarketing\b|\bpazarlama\b|\bcopywriting\b|satis metni|reklam metni",
    "yazi": r"\bhumanizer\b|yapay zeka izi",
    "belge": r"belge okuma|\bmarkitdown\b",
    "deneme": r"site denemesi",
    "tasarim": r"tasarim (denetimi|kurallari|sistemi)|design system|\bui ux\b|\bdiyagram\b",
}
CATEGORY_RX = {k: re.compile(v) for k, v in CATEGORY.items()}
# shelf tags (a whole shelf of the catalog: "muzik" holds whisper and Demucs too), never a category on their own
SHELF = frozenset(
    {"ses-muzik", "muzik", "ses", "edit-araclari", "kurgu", "video-uretim", "gorsel-3d", "motion-kod", "ajan-model"}
    | {"kisa-video-edit", "pazarlama-urun"}
)
PRICE_CATEGORY = (  # a template item's price id names what it makes
    ("gemini_gorsel", "gorsel"), ("gorsel", "gorsel"), ("veo", "video"), ("kling", "video"), ("video", "video"),
    ("elevenlabs", "ses"), ("tts", "ses"), ("muzik", "muzik"), ("capcut", "kurgu"), ("kurgu", "kurgu"),
)  # fmt: skip
# An agent's own step that did not say what it makes (yapar), by its words: word patterns have no meaning (31 Oct: a
# scene list got a voice tool from its stage's name), so they are only the fallback for an agent that left it out.
STEP_RX = {k: re.compile(v) for k, v in {
    "arastirma": r"\barastir|\breferans (topla|bul)|\bkaynak (tara|topla|bul)",
    "kurgu": r"\bkurgu|\bmontaj|\bkesim|\baltyazi|\bedit\b",
    "muzik": r"\bmuzik",
    "ses": r"\bseslendir|\bses (kayd|duzen|miks|temiz)|\bdublaj",
    "video": r"\b(video|klip|animasyon) (uret|olustur)",
    "gorsel": r"\b(gorsel|afis|kapak|logo|illustrasyon) (uret|olustur|tasarla|hazirla)",
    "pazarlama": r"\bpazarlama|\bkampanya (plan|hazirla|kur)|\breklam metni|\bsatis metni",
    "tablo": r"\bexcel|\bxlsx\b|\btablo (duzenle|hazirla|kur|yap)|\bformul",
    "belge": r"\b(belge|pdf|docx)\w* (oku|cevir)",
    "tasarim": r"\btasarim (denet|sistem|kural)|\bdiyagram",
    "deneme": r"\bsite\w* (dene|test)|\btarayicida (dene|ac)",
}.items()}  # fmt: skip
MIN_SCORE = 2.0  # below this a match is not confident: connected, learned or evidence A/B is needed
EN_COK_ARAC = 2


def card_categories(k: dict[str, Any]) -> set[str]:
    etk = " ".join(t for t in k.get("tags") or [] if yetenek.anahtar(t) not in SHELF)
    t = yetenek.anahtar(" ".join([str(k.get("name") or ""), etk, str(k.get("what_for") or "")]))
    return {c for c, rx in CATEGORY_RX.items() if rx.search(t)}


def step_categories(kalem: dict[str, Any], asama: str = "") -> set[str]:
    """What the step makes. Template: its price id (a thinking step is priced as the agent's own step: none). Pack:
    a making step by its own words, a research step "arastirma"; brief, plan, check and delivery steps: none."""
    f = str(kalem.get("fiyat") or (kalem.get("tahmin") or {}).get("fiyat_id") or "")
    for on, c in PRICE_CATEGORY:
        if on in f:
            return {c}
    if kalem.get("yapar") == "yok":
        return set()
    if kalem.get("yapar") in CATEGORY_RX:  # the agent that wrote the step said what it makes
        return {kalem["yapar"]}
    if kalem.get("asama_ad"):  # the agent wrote this step and did not say: its stage's words and its own
        t = yetenek.anahtar(
            " ".join([str(kalem["asama_ad"]), str(kalem.get("ne") or ""), str(kalem.get("cikti") or "")])
        )
        return {c for c, rx in STEP_RX.items() if rx.search(t)}
    if asama == "arastirma":
        return {"arastirma"}
    if asama == "uretim" or kalem.get("uretim"):
        t = yetenek.anahtar(" ".join([str(kalem.get("ne") or ""), str(kalem.get("cikti_turu") or "")]))
        return {c for c, rx in CATEGORY_RX.items() if rx.search(t)} or {
            c for c, w in (("video", "video"), ("gorsel", "gorsel"), ("ses", "ses"), ("muzik", "muzik")) if w in t
        }
    return set()


def tool_score(k: dict[str, Any], connected_: set[str], ogrenme: dict[str, Any]) -> float:
    """Connected / mine first (5), then what the run log taught (rota_shared.kosu.ogren ayar, -4..4), then evidence
    A 3 / B 2 / C 1, verified 1 and a quality gate 1, then free 0.5."""
    p = 5.0 if (k.get("mine") or k["id"] in connected_) else 0.0
    p += float((ogrenme.get(k["id"]) or {}).get("ayar") or 0)
    p += {"A": 3, "B": 2, "C": 1}.get(k.get("evidence") or "", 0) + (1 if k.get("verified") else 0)
    p += 1 if k.get("quality_gate") else 0  # Y14: a tool that measures its own output goes before one that does not
    return p + (0.5 if k.get("free") is True else 0)


def step_tools(
    cards_: list[dict[str, Any]],
    kategori: set[str],
    connected_: set[str] | None = None,
    ogrenme: dict[str, Any] | None = None,
    n: int = EN_COK_ARAC,
) -> list[dict[str, Any]]:
    """At most n tools for a step that makes something in ``kategori``: the card must be in one of those categories
    (its own name / tags / what_for, card_categories), a tool kind, not a list ("awesome-..."), and score at least
    MIN_SCORE (tool_score). None is honest: the research card picks then."""
    if not kategori:
        return []
    connected_, ogrenme = connected_ or set(), ogrenme or {}
    out = []
    for k in cards_:
        if (
            k["kind"] not in TOOL_KINDS
            or str(k["name"]).lower().startswith("awesome")
            or not (card_categories(k) & kategori)
        ):
            continue
        p = tool_score(k, connected_, ogrenme)
        if p >= MIN_SCORE:
            out.append((-p, k["id"], k))
    out.sort(key=lambda t: t[:2])
    return [t[-1] for t in out[:n]]


def plan_card(k: dict[str, Any], connected_: set[str], neden: str = "") -> dict[str, Any]:
    """One tool as the plan carries it: name, kind, free / paid / not checked, connected, why, how to start it.
    baglanir: an MCP server, API or model (or a card with a one-click start) is connected; a site is opened and a
    library or skill is used inside the work, so only the first kind is ever "not connected"."""
    run = k.get("run") or {}
    return {
        "id": k["id"],
        "ad": k["name"][:60],
        "tur": k["kind"],
        "ucret": ucret(k["free"]),
        "baglanir": k["kind"] in ("mcp", "api", "model") or bool(run),
        "bagli": k["layer"] == "mine" or k["id"] in connected_,
        "neden": neden[:160],
        "calistir": run,
        "nasil": k["how_to_connect"][:200],
        "link": k["link"],
    }


def _proposal(q: dict[str, Any]) -> Any:
    return q.get("connection_proposal") or q.get("baglanti_oneri")  # the old name, stored before Tur 25


def oner(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST PROPOSE, connection_propose (an engine route, getir.ROUTES: an agent's write needs no page versions): one
    question for the person, never a connection. Same card + same project: the waiting question is returned, not a
    second one (checked inside the store's write, so two calls at once still make one)."""
    read: Read = lambda n, e: oku(store, n, e)  # noqa: E731
    wid, kid = str(req.get("work_id") or "")[:60], str(req.get("card") or "")[:120]
    neden, adim = str(req.get("why") or "").strip()[:300], str(req.get("step") or "").strip()[:200]
    if not wid or not kid or not neden:
        raise Hata("MISSING_FIELD", "work_id, card and why are required.", field="card" if wid else "work_id")
    is_ = next((x for x in read("kartlar", []) or [] if isinstance(x, dict) and x.get("id") == wid), None)
    if is_ is None:
        raise Hata("NOT_FOUND", "No work item with that work_id.", field="work_id")
    k = next((x for x in katalog(read) if x["id"] == kid), None)
    if k is None:
        raise Hata("NOT_FOUND", "No catalog card with that id; take one from capability_search.", field="card")
    proje = str(is_.get("proje") or is_.get("proje_id") or "")
    uyan = read("uyandirma", []) or []
    bekle = sonraki(
        "wait_for_event",
        "The person answers Connect or Not needed; keep doing your other work meanwhile.",
        son=uyan[-1]["no"] if uyan else 0,
    )
    if kid in bagli(read):
        return kzarf({"card": kid, "status": "connected"}, next_step=sonraki("own_tools_list", "Connected: use it."))
    pk = plan_card(k, set(), neden)
    q = {
        "id": getir.yeni_id("bo", 10),
        "soru": m("connection_proposal_question", ad=pk["ad"].split(" (")[0]),
        "secenekler": [m("connection_proposal_connect"), m("connection_proposal_skip")],
        "onerilen": 0,
        "neden": neden,
        "durum": "bekliyor",
        "kimden": actor.get("id"),
        "is": wid,
        "proje": proje,
        "tarih": date.today().isoformat(),
        "connection_proposal": {
            "kart": kid,
            "ad": pk["ad"],
            "tur": pk["tur"],
            "ne": k["what_for"][:300],
            "ucret": pk["ucret"],
            "kanit": k["evidence"],
            # what was checked, else the card's evidence sentence (a bare grade letter is already in kanit)
            "kanit_notu": (k["verified_what"] or (k["evidence_note"] if len(k["evidence_note"]) > 3 else ""))[:300],
            "lisans": k["licence"],
            "calistir": pk["calistir"],
            "nasil": pk["nasil"],
            "link": pk["link"],
            "adim": adim,
        },
    }

    def add_(S: list[dict[str, Any]]) -> dict[str, Any]:
        eski = next((x for x in S if (_proposal(x) or {}).get("kart") == kid and x.get("proje") == proje), None)
        if eski is not None:
            durum = "answered" if eski.get("durum") == "cevaplandi" else "waiting"
            return {"id": eski["id"], "card": kid, "status": durum, "answer": eski.get("cevap"), "duplicate": True}
        S.append(q)
        return {"id": q["id"], "card": kid, "status": "waiting", "one_click": bool(pk["calistir"])}

    d = degistir(store, "sorular", [], add_)
    if not d.get("duplicate"):
        olay(store, actor, "connection_propose", q["id"], f"asked to connect {kid}", reason=req.get("reason"))
    return kzarf(d, next_step=bekle)


def _flag(v: Any) -> bool:
    return str(v).lower() in ("1", "true", "yes")


def handle(
    method: str, path: str, req: dict[str, Any], read: Read, write: Write, actor: dict[str, Any]
) -> tuple[int, dict[str, Any]] | None:
    if path not in ROUTES:
        return None
    zarf = lambda d: {"ok": True, "data": d, "warnings": [], "cost": {"credits": 0}, "next_step": None}  # noqa: E731
    if method == "GET" and path == SEARCH:
        try:
            limit = int(req.get("limit") or 10)
        except ValueError:
            limit = 10
        q = str(req.get("q") or req.get("query") or "")[:300]
        from pano_core import kosu  # noqa: PLC0415 - kosu reads the card core

        ogr = kosu.ogrenme_oku(read, str(req.get("proje") or "") or None)
        return 200, zarf(
            ara(read, q, str(req.get("asama") or ""), str(req.get("tur") or ""), _flag(req.get("ucretsiz")), limit, ogr)
        )
    if actor.get("kind") != "human":  # the face's lists and every write are the person's (ADR 0003)
        return 403, {"ok": False, "hata": "insan"}
    if method == "GET" and path == ROUTE:
        return 200, zarf({"katalog": katalog(read), "benim": benimkiler(read)})
    if method != "POST" or path == ROUTE:
        return 405, {"ok": False}
    try:
        if path == GETIR:
            return 200, zarf(import_old(read, write, str(req.get("yol") or ""), katalog(read)))
        return 200, zarf(ekle(read, write, str(req.get("id") or ""), str(req.get("proje") or "")))
    except (ValueError, OSError) as e:
        return 400, {"ok": False, "hata": str(e)}
