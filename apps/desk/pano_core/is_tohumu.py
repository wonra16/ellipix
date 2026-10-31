"""A person's short sentence, without a helper connected, still gets its own trade's plan (29 Oct: "a new person cannot
give this much detail"). veri_tohum/is_tohumlari.json holds the everyday jobs: who it is for, the final output, three
directions, three questions, at least three techniques, the bar, the stages. Order of what plans a job: an opened pack,
then a production line (pano_core.hat, through the job's ring), then a seed here, then the kind's template.

Also the code gates every plan passes, whoever wrote it: who really does an item (a person only for real human work),
what a making item is made with (the person's producer slot), and whether its numbers agree.
"""

from __future__ import annotations

import json
import re
import shutil
from functools import lru_cache
from pathlib import Path
from typing import Any

from rota_shared import yetenek

VERI = Path(__file__).resolve().parents[1] / "veri_tohum" / "is_tohumlari.json"
YUVA_TURLERI = ("gorsel", "video", "ses", "muzik")  # what a producer slot makes (uretici_yuvalari.YUVALAR)
YOLLAR = ("ucretsiz", "karma", "en_iyisi")  # K35: the person's way; the bar is the same on every way
SONRA = re.compile(r"^(sonra|henuz)\b")  # "I will say later" is not an answer to the sheet's field

# on folded words (yetenek.anahtar): a list or a note ABOUT shooting is the agent's, the shooting itself is the person's
_CEK = r"(cek\w*|klip\w*|goruntu\w*|fotograf\w*|video\w*)"
_ALET = r"(telefon\w*|kamera\w*)"
FIZIKSEL = re.compile(
    rf"\b{_ALET}\b.{{0,40}}\b{_CEK}\b|\b{_CEK}\b.{{0,40}}\b{_ALET}\b|\bham (cekim|goruntu)|\bcekim (yap|gun)"
    r"|\b(yeri|olcu\w*) (olc|al)\b|\b(mekan|dukkan|urun)\w* (cek|fotograf)"
)
HAKKINDA = re.compile(r"\b(liste\w*|not\w*|plan\w*|senaryo\w*|brif\w*|tarif\w*|storyboard|kontrol\w*)\b")
INSAN = re.compile(
    r"\b(onay\w*|imzala\w*|dinle\w*|yayinla\w*|paylas\b|paylasim\w*|gonder\b|ode\b|odeme\w*|satin al\w*"
    r"|mahkemeye sun|bas\w*a ver|teslim/gelen|malzeme\w* ver|olgu\w*)"
)


@lru_cache(maxsize=1)
def veri() -> dict[str, Any]:
    with open(VERI, encoding="utf-8") as f:
        return json.load(f)


# the share line the New job page appends (web/bolumler/yeni.js): where it goes never says what the job is
YER_SATIRI = re.compile("(Payla\u015f\u0131lacak yer|Where it goes): [^.]*\\.?")


def is_cumlesi(hayal: str) -> str:
    """The sentence without its share line, for everything that picks a job by its words."""
    return YER_SATIRI.sub("", str(hayal or ""))


def bul(hayal: str) -> dict[str, Any] | None:
    """The seed the sentence names: the first whose words match (the file's order settles an overlap)."""
    t = yetenek.anahtar(is_cumlesi(hayal))
    return next((s for s in veri()["tohumlar"] if re.search(s["tetik"], t)), None)


def tohum(sid: str) -> dict[str, Any] | None:
    return next((s for s in veri()["tohumlar"] if s["id"] == sid), None)


def kartlar() -> list[dict[str, Any]]:
    """The starters on the New job page: a card per job, its example sentence and three directions."""
    return [
        {f: s[f] for f in ("id", "baslik", "alt", "ornek", "yonler")}
        for s in (tohum(i) for i in veri()["baslangic_kartlari"])
        if s
    ]


def fiziksel(ne: str) -> bool:
    """Only a person's hands can do it: shooting, measuring a place. "A shot list" is the agent's."""
    t = yetenek.anahtar(str(ne or ""))
    return bool(FIZIKSEL.search(t)) and not HAKKINDA.search(t)


def gercek_insan(ne: str, yapar: str = "") -> bool:
    """Real human work. "Pick the direction" is a person's decision; "pick and cut the music" is making (yapar says)."""
    t = yetenek.anahtar(str(ne or ""))
    secim = yapar in ("", "yok") and re.search(r"\x08sec(in|iniz)?\x08", t)
    return fiziksel(ne) or bool(INSAN.search(t) or secim)


def yuva_turu(kalem: dict[str, Any], asama: str = "") -> str:
    """The producer slot an item's work belongs to, or ''."""
    from pano_core import source_catalog as kk  # noqa: PLC0415 - source_catalog reads the map through plan

    kat = kk.step_categories(kalem, asama)
    return next((y for y in YUVA_TURLERI if y in kat), "")


def ureticiler(store: Any, yuva: str) -> list[str]:
    from pano_core import uretici_yuvalari  # noqa: PLC0415 - it reads mcp_agi, which reads the card core

    return [str(g.get("ad") or "") for g in uretici_yuvalari.zincir(store, yuva) if g.get("ad")]


def yetenek_satirlari(store: Any) -> list[str]:
    """What the writing agent really has here, so it never gives the person work it can do (31 Oct: voice, music and
    edit went to "you" on a desk with ffmpeg and producers)."""
    from pano_core import source_catalog as kk  # noqa: PLC0415
    from pano_core.kart import oku  # noqa: PLC0415

    L = []
    komut = [c for c in ("ffmpeg", "ffprobe") if shutil.which(c)]
    if shutil.which("npx"):
        komut.append("npx hyperframes (HTML to video, audio, beats, render)")
    if komut:
        L.append("Commands you can run: " + ", ".join(komut))
    for y in YUVA_TURLERI:
        ad = ureticiler(store, y)
        L.append(
            f"{y}: "
            + (", ".join(ad) if ad else "no producer chosen yet (say kim ajan; the sheet asks the person to pick one)")
        )
    baglar = sorted(kk.bagli(lambda n, e: oku(store, n, e)))[:8]
    if baglar:
        L.append("Connected tools: " + ", ".join(baglar))
    return L


def yerel_is(hayal: str) -> bool:
    t = yetenek.anahtar(str(hayal or ""))
    return any(re.search(r["tetik"], t) for r in veri()["kim_kurallari"][:1])


def kim_oner(hayal: str) -> str:
    t = yetenek.anahtar(str(hayal or ""))
    return next((r["kim"] for r in veri()["kim_kurallari"] if re.search(r["tetik"], t)), "")


def netlesme(hayal: str, s: dict[str, Any] | None, tur: str, sn: int, h: Any = None) -> dict[str, Any]:
    """ "Did you mean this?" (Lovable's way, E2): the plan proposes the sentence, who for and the final output itself;
    the person corrects, never fills in."""
    hat_t = veri()["hat_tohum"] if h else None
    kim = (s or {}).get("kim_icin") or kim_oner(hayal)
    if h:
        cikti = hat_t["son_cikti"].format(sn=sn)
    else:
        cikti = (s or {}).get("son_cikti") or veri()["tur_cikti"].get(tur, "")
    cumle = (s or {}).get("netlesme", "").format(hayal=hayal.strip()[:200]) if s else ""
    return {"cumle": cumle, "kim_icin": kim, "son_cikti": cikti, "his": (hat_t or s or {}).get("his", ""),
            "kaynak": "tohum" if s or h else "cumle", "onay": False}  # fmt: skip


def _hat_kisi(a: dict[str, Any], yerel: bool) -> list[dict[str, Any]]:
    """The person's own items on a line: three calls only, the line's own note (music, style and frames, a fact)."""
    kisi = veri()["hat_tohum"]["kisi"]
    anahtar = "h3_yerel" if a["id"] == "h3" and yerel else a["id"]
    return [dict(kisi[anahtar])] if anahtar in kisi else []


HAT_ASAMA = {"niyet": "plan", "kartlar": "plan", "kontrol": "teslim"}  # a line's stage on the board's five
HAT_YAPAR = {"h3": "yok", "h4": "muzik", "h6": "kurgu", "h7": "kurgu"}


def okunur_arac(ad: str) -> bool:
    """A line's tool a person can read: not a command, a file or a skill's id."""
    return not re.search(r"npx|--|<|\.\w+\b|\A[a-z]+(-[a-z]+)*\Z|\Ahyperframes|\Amedia-", ad)


def hat_ham(h: dict[str, Any], hayal: str) -> list[dict[str, Any]]:
    """A production line as plan stages, in the writer's own shape: every stage its own step with its measure, the
    line's tools named, the person called only where the line says so."""
    yerel, out = yerel_is(hayal), []
    for a in h["adimlar"]:
        ne = a["ad"]
        if a["id"] == "h3" and yerel:  # the line's own note: on a local job this stage turns to a real shoot
            ne = veri()["hat_tohum"]["yerel_h3"]
        kal = [{"ne": ne, "kim": "ajan", "yapar": HAT_YAPAR.get(a["id"], "yok"), "olcut": a["kabul"], "hat": a["id"],
                "hat_arac": [x["ad"] for x in a.get("araclar") or [] if x.get("durum") != "eksik"]}]  # fmt: skip
        out.append(
            {"ad": a["ad"], "asama": HAT_ASAMA.get(a["asama"], a["asama"]), "kalemler": kal + _hat_kisi(a, yerel)}
        )
    return out


def hat_birlestir(raw: list[Any], h: dict[str, Any], hayal: str) -> list[Any]:
    """An agent's plan on a line job keeps the line: its stages stay where they say they belong (hat, else their words),
    a stage of the line it left out comes back from the line."""
    no = {a["id"]: a["no"] for a in h["adimlar"]}

    def yer(a: dict[str, Any], son: int) -> int:
        said = str(a.get("hat") or "")
        if said in no:
            return no[said]
        t = yetenek.anahtar(
            " ".join(
                [
                    str(a.get("ad") or ""),
                    *[str(k.get("ne") or "") for k in a.get("kalemler") or [] if isinstance(k, dict)],
                ]
            )
        )
        return next((x["no"] for x in h["adimlar"] if x.get("anahtar") and re.search(x["anahtar"], t)), son)

    yerli, son = [], 0
    for a in (x for x in raw if isinstance(x, dict)):
        son = yer(a, son)
        yerli.append((son, a))
        adim = next((x for x in h["adimlar"] if x["no"] == son), None)
        for k in a.get("kalemler") or [] if adim else []:
            if isinstance(k, dict):
                k["hat"] = adim["id"]
                k["hat_arac"] = [x["ad"] for x in adim.get("araclar") or [] if x.get("durum") != "eksik"]
    var = {n for n, _ in yerli}
    eksik = [
        (no[str(a["kalemler"][0]["hat"])], a) for a in hat_ham(h, hayal) if no[str(a["kalemler"][0]["hat"])] not in var
    ]
    birlesik = [a for _, a in sorted([*yerli, *eksik], key=lambda t: t[0])]
    if eksik:  # the agent's item numbers no longer hold: the order falls back to "the stage before"
        for a in birlesik:
            for k in a.get("kalemler") or []:
                if isinstance(k, dict):
                    k.pop("once", None)
    return birlesik


def arastirma_sart(raw: list[Any]) -> list[Any]:
    """Step two of the skeleton is research: a plan that left it out gets it first (31 Oct: the sheet said "research
    is the first card" and no such card existed). Later items wait one number more."""
    if any(isinstance(a, dict) and str(a.get("asama") or "").lower() == "arastirma" for a in raw):
        return raw
    if any(
        isinstance(a, dict) and re.search(r"arastir|research", yetenek.anahtar(str(a.get("ad") or ""))) for a in raw
    ):
        return raw
    for a in raw:
        for k in (a.get("kalemler") or []) if isinstance(a, dict) else []:
            if isinstance(k, dict) and isinstance(k.get("once"), list):
                k["once"] = [_kaydir(x) for x in k["once"]]
    from pano_core.kart import m  # noqa: PLC0415

    return [
        {"ad": m("asama_arastirma"), "asama": "arastirma", "kalemler": [
            {"ne": m("tohum_arastirma_ne"), "kim": "ajan", "yapar": "arastirma", "cikti": "plan/CITA.md",
             "olcut": m("tohum_arastirma_olcut"), "once": []}]},
        *raw,
    ]  # fmt: skip


def _kaydir(x: Any) -> Any:
    n = re.fullmatch(r"[Kk]?0*([1-9][0-9]*)", str(x).strip())
    return int(n.group(1)) + 1 if n else x


_SN = re.compile(r"(\d{1,3})\s*(?:-\s*(\d{1,3})\s*)?(?:sn|saniye)\b")
_ADET = re.compile(r"(\d{1,3})\s*(sahne|klip|kare|plan)\b")
_SUREVI = re.compile(r"seslendirme|ses kayd|script|senaryo|metin|film|montaj|kurgu|muzik|anlatim|video")


def sayi_celiskileri(kart: dict[str, Any], sn: int) -> list[dict[str, Any]]:
    """Numbers on one plan that cannot both be true (31 Oct: a 30 s film with a 45-60 s voice script; 6 scenes, 8
    frames).
    Each is {kod, ...}; the sheet says it, the writing agent gets one pass to fix it. Only a story's own lines are
    compared; a per-clip length ("her klip 3 sn") is not a total."""
    out: list[dict[str, Any]] = []
    adet: dict[str, dict[int, str]] = {}
    for a in kart.get("asamalar") or []:
        for k in a.get("kalemler") or []:
            t = yetenek.anahtar(f"{k.get('ne') or ''} {k.get('cikti') or ''} {k.get('olcut') or ''}")
            if sn and _SUREVI.search(t) and not re.search(r"\b(her|klip basi|sahne basi|ilk|en cok|kadar)\b", t):
                for x in _SN.finditer(t):
                    ust = int(x.group(2) or x.group(1))
                    if ust > sn * 1.2:
                        out.append({"kod": "sure", "ne": str(k.get("ne") or "")[:80], "sayi": x.group(0), "sn": sn})
            for x in _ADET.finditer(t):
                adet.setdefault(x.group(2), {}).setdefault(int(x.group(1)), str(k.get("ne") or "")[:80])
    for ad, sayilar in adet.items():
        if len(sayilar) > 1:
            a_, b_ = sorted(sayilar)[:2]
            out.append({"kod": "adet", "ad": ad, "a": a_, "b": b_})
    kare, sahne = max(adet.get("kare") or [0]), max(adet.get("sahne") or [0])
    if kare and sahne and kare < sahne:
        out.append({"kod": "kare", "kare": kare, "sahne": sahne})
    return out[:6]


# on folded words: what an answer means for the plan, in any wording the person types (rows 6-8)
ETKILER = (
    ("cekimsiz", r"\bcekim(im|ler)? yok\b|\bno footage\b"),
    ("ai_ses", r"\byapay zeka sesi\b|\bai voice\b"),
    ("kendi_ses", r"\bkendi ses(in|im)\b|\bmy own voice\b"),
    ("sessiz", r"\bses yok\b|\bno voice\b"),
    ("uretici_sec", r"\bgorsel ureticimi sec|\bchoose my image maker\b"),
)
CEKIM_ISI = re.compile(r"\btelefon\w*\b.*\b(cek\w*|kayit)|\bcekim listesi|\bham cekim|\bshot list|\bgercek malzeme\b")
GERCEK_ORAN = re.compile(r"%\s*\d+.*\bgercek\b|\bgercek\b.*%\s*\d+|\bgercek (malzeme|goruntu|cekim)")
SES_ISI = re.compile(r"\bseslendirme|\bses (uret|kayd)|\bvoice ?over\b")
CEVAP_ALANLARI = ("asamalar", "teknik", "tohum_cita")  # what the answers rewrite; cevap_taban keeps them as they came


def cevap_etkileri(sorular: list[dict[str, Any]]) -> list[str]:
    t = " | ".join(yetenek.anahtar(str(q.get("cevap") or "")) for q in sorular or [])
    return [ad for ad, desen in ETKILER if re.search(desen, t)]


def cekimsiz_uygula(kart: dict[str, Any], m: Any) -> None:
    """No footage: no phone shoot, no shot list, no real-footage share; the material stage is made of type and drawing
    and the last item makes the delivery say so."""
    yeni = []
    for a in kart["asamalar"]:
        kal = []
        for k in a["kalemler"]:
            ne = yetenek.anahtar(str(k.get("ne") or ""))
            if k.get("hat") == "h3" and k.get("kim") == "ajan" and (CEKIM_ISI.search(ne) or GERCEK_ORAN.search(ne)):
                k.update(ne=m("cekimsiz_malzeme_ne"), olcut=m("cekimsiz_malzeme_olcut"))
                a["ad"] = k["asama_ad"] = m("cekimsiz_asama")
            elif fiziksel(ne) or CEKIM_ISI.search(ne):
                continue
            elif GERCEK_ORAN.search(yetenek.anahtar(str(k.get("olcut") or ""))):
                k["olcut"] = m("cekimsiz_malzeme_olcut")
            if k.get("hat_arac"):
                k["hat_arac"] = [x for x in k["hat_arac"] if not re.search(r"telefon|ekran g", x)]
            kal.append(k)
        if kal:
            a["kalemler"] = kal
            yeni.append(a)
    kart["asamalar"] = yeni
    tk = [
        t for t in kart.get("teknik") or [] if not GERCEK_ORAN.search(yetenek.anahtar(f"{t.get('ad')} {t.get('ne')}"))
    ]
    kart["teknik"] = [{"ad": m("cekimsiz_teknik_ad"), "ne": m("cekimsiz_teknik_ne")}, *tk]
    kart["tohum_cita"] = [c for c in kart.get("tohum_cita") or [] if not GERCEK_ORAN.search(yetenek.anahtar(str(c)))]
    son = yeni[-1]["kalemler"][-1] if yeni else None
    if son:
        son["olcut"] = " \u00b7 ".join(x for x in (str(son.get("olcut") or ""), m("cekimsiz_olcut")) if x)[:300]


def sessiz_uygula(kart: dict[str, Any]) -> None:
    """No voice: a voice item the plan already had goes."""
    for a in kart["asamalar"]:
        a["kalemler"] = [k for k in a["kalemler"] if not SES_ISI.search(yetenek.anahtar(str(k.get("ne") or "")))]
    kart["asamalar"] = [a for a in kart["asamalar"] if a["kalemler"]]


def ses_eksik(kart: dict[str, Any]) -> tuple[bool, bool, bool]:
    """Which of the voice cards (script, voice, on-screen text) the plan still lacks; an agent may have written them."""
    t = " | ".join(yetenek.anahtar(str(k.get("ne") or "")) for a in kart["asamalar"] for k in a["kalemler"])
    return (
        not re.search(r"\bseslendirme metni|\bses metni|\bscript\b", t),
        not SES_ISI.search(t),
        not re.search(r"\bgeri yazi|\baltyazi|\bsubtitle|\bcaption", t),
    )


def ses_yeri(kart: dict[str, Any]) -> int:
    """Where the voice stages go: before the film is built, whoever wrote the plan."""
    for i, a in enumerate(kart["asamalar"]):
        t = yetenek.anahtar(f"{a.get('ad')} {' '.join(str(k.get('ne')) for k in a['kalemler'])}")
        if any(k.get("hat") == "h6" for k in a["kalemler"]) or re.search(r"\bkurgu\b|\byapim\b|\bedit\b", t):
            return i
    return max(0, len(kart["asamalar"]) - 1)


def genel_paket(s: dict[str, Any] | None, h: Any) -> dict[str, Any]:
    kaynak = veri()["hat_tohum"] if h else s or veri()["genel"]
    return {"teknik": [dict(t) for t in kaynak["teknik"]], "tohum_cita": list(kaynak["cita"])}


def aday_sorusu() -> dict[str, Any]:
    """A vague sentence (#20): "which of these is it?" with the everyday jobs; the pick plans it as that job."""
    d = veri()["aday_soru"]
    ad = [x["baslik"] for x in kartlar()[:5]]
    return {"id": "aday", "soru": d["soru"], "secenekler": [*ad, d["yok"]], "onerilen": len(ad), "neden": d["neden"],
            "alan": "", "aday": True, "cevap": ""}  # fmt: skip


def sorular(s: dict[str, Any], hafiza: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """A seed's questions; what this person told an earlier job (the shop's name) comes back as the first choice
    (E5)."""
    out = []
    for q in s["sorular"]:
        q = {**q, "secenekler": list(q["secenekler"]), "cevap": ""}
        bilinen = (hafiza or {}).get(str(q.get("hatirla") or ""))
        if bilinen and bilinen not in q["secenekler"]:
            q["secenekler"].insert(0, bilinen)
            q["onerilen"] = 0
        out.append(q)
    return out
