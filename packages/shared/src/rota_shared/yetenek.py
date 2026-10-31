"""Capability map (#445): one schema for every tool, skill, MCP, API and site we know (packages/yetenek/kartlar.json),
and a rule-based picker that offers 3-7 of them for one plan step. No model: words, tags, sectors and stage only.

A card: id, ad, link, tur, asamalar (the 8 pack stages it serves), sektorler, etiketler, girdi, cikti, baglanti,
kanit, lisans (as written; null = unknown), ucretsiz (null = unknown), arsivli and son_push (from the repo host;
null = not checked, never guessed), yalniz_baglan (code may not be copied: copyleft, service or unknown licence) and
lisans_bozuk (a code repo with no known licence, or a non-commercial one). The picker never offers an archived card,
one whose licence is broken, or one marked kurulmaz (an info / method-source card: read, never installed).
Optional: npm / pypi / komut (how a one-click start runs it), kalite_kapisi (the tool measures its own output: Y14),
kopyalanmaz (a special licence: never into a pack of ours, whatever the licence word says).

U5 (context cost): a card may carry baglam {arac?, bayt, govde?}. bayt is what every agent reads before it does
anything: an MCP's tool definitions (tools/list, measured when the person brings it, arac = tool count) or a skill's
name and description (Agent Skills load progressively). govde is a skill's SKILL.md body, read only when it is used.
On a tie a skill whose up-front bytes are fewer goes before a heavier MCP (hafif_once).

U3 (maliyet.json next to the map, ours): a ready-asset source (tur "hazir_varlik": varlik words, atif, tarif) is
offered before anything is made (hazir_varlik); a video tool may carry onizleme_yolu / bitis_yolu (a cheap or local
draft route and the paid finish route, each with a price-table id or null when the table has no row).
"""

from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

from rota_shared.text import search_key

EN_AZ, EN_COK = 3, 7
_DUR = frozenset(
    "ile ve veya icin bir bu su olan gibi ama the and for with from into how yap yaz yapalim olsun lazim tek son"
    " plan liste listesi kart karti adim basina sonuc kaydi hazirla hazir".split()  # step words every card has
)
SERBEST = re.compile(r"\b(mit|apache|bsd|cc0|unlicense|isc|mpl|0bsd|zlib|cc-by(?!-nc))", re.I)
KOPYALI = re.compile(r"\b(agpl|gpl|lgpl|sspl|elastic|busl|sustainable use)", re.I)
TICARI_OLMAYAN = re.compile(r"(ticari olmayan|ticari kullanim yasak|non-?commercial|-nc\b)", re.I)
BILINMIYOR = re.compile(r"^\s*(yok|bilinmiyor|belirsiz|belirtilmemi|noassertion|none|other)", re.I)
KOD_DEPOSU = re.compile(r"^https?://(www\.)?(github\.com|gitlab\.com|codeberg\.org)/", re.I)


@lru_cache(maxsize=65536)  # pure; a plan draft folds the same few hundred words ~60k times
def anahtar(s: str) -> str:
    """Accent-, case- and dotless-i-insensitive form (the Turkish letters fold to ASCII)."""
    return unicodedata.normalize("NFKD", search_key(s)).encode("ascii", "ignore").decode()


def lisans_bayraklari(lisans: str | None, link: str, tur: str = "") -> dict[str, bool]:
    """yalniz_baglan: we may connect to it but never copy its code. lisans_bozuk: never offered."""
    lis = (lisans or "").strip()
    bilinmiyor = not lis or bool(BILINMIYOR.match(lis))
    kod = bool(KOD_DEPOSU.match(link or "")) or anahtar(tur) in ("acik_kaynak", "acik kaynak", "kutuphane")
    bozuk = bool(TICARI_OLMAYAN.search(anahtar(lis))) or (bilinmiyor and kod)
    serbest = bool(SERBEST.search(lis)) and not KOPYALI.search(lis) and not TICARI_OLMAYAN.search(anahtar(lis))
    return {"yalniz_baglan": not serbest, "lisans_bozuk": bozuk}


def yukle(yol: Path) -> list[dict[str, Any]]:
    """The cards, or none when the map is not on this machine (the plan then shows no tool line).
    The curated tags next to the map (etiketler.json) are joined in: the map is generated, the tags are ours."""
    try:
        data = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    kartlar = [k for k in data.get("kartlar", []) if isinstance(k, dict)] if isinstance(data, dict) else []
    varsayilan: dict[str, Any] = {}
    for ad in (MALIYET_DOSYA, SECILMIS_DOSYA, IS_ARACLARI_DOSYA):
        try:
            ek = json.loads((yol.parent / ad).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            ek = {}
        kartlar = maliyet_ekle(kartlar, ek) if isinstance(ek, dict) else kartlar
        if isinstance(ek, dict) and isinstance(ek.get("varsayilan"), dict):
            varsayilan = ek["varsayilan"]
    kartlar = doldur(kartlar, varsayilan)
    try:
        sozluk = json.loads((yol.parent / ETIKET_DOSYA).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return kartlar
    return etiketle(kartlar, sozluk) if isinstance(sozluk, dict) else kartlar


ETIKET_DOSYA = "etiketler.json"
MALIYET_DOSYA = "maliyet.json"
SECILMIS_DOSYA = "secilmis.json"  # E4: hand-picked cards from other projects (licence checked, linked, not copied)
IS_ARACLARI_DOSYA = "is_araclari.json"  # the real repos of the work tools (read with gh api, not installed)
HAZIR = "hazir_varlik"
HAZIR_EN_COK = 3


def maliyet_ekle(kartlar: list[dict[str, Any]], ek: dict[str, Any]) -> list[dict[str, Any]]:
    """Our curated cards and fields (maliyet.json) on the generated map (copies): ``kartlar`` are added when their id
    is new, ``ek`` {card id: fields} is merged; the licence flags are worked out again from the merged licence."""
    alan = {str(i): v for i, v in (ek.get("ek") or {}).items() if isinstance(v, dict)}
    out = []
    for k in kartlar:
        if str(k.get("id")) in alan:
            k = {**k, **alan[str(k.get("id"))]}
            k.update(lisans_bayraklari(k.get("lisans"), str(k.get("link", "")), str(k.get("tur", ""))))
        out.append(k)
    var = {str(k.get("id")) for k in out}
    for k in ek.get("kartlar") or []:
        if isinstance(k, dict) and str(k.get("id")) not in var:
            out.append({**k, **lisans_bayraklari(k.get("lisans"), str(k.get("link", "")), str(k.get("tur", "")))})
    return out


def doldur(kartlar: list[dict[str, Any]], v: dict[str, Any]) -> list[dict[str, Any]]:
    """K23 + G22: the empty fields of a generated card, from what the card itself says (copies, the map is not changed).
    how to connect: an honest line by its kind (never "installed"). sector: its shelf tag (raf_sektor). free: a code
    repo under a permissive licence is free to use; a paid service behind it stays the card's own note."""
    bag, raf = v.get("baglanti") or {}, v.get("raf_sektor") or {}
    out = []
    for k in kartlar:
        kod = bool(KOD_DEPOSU.match(str(k.get("link") or "")))
        ek: dict[str, Any] = {}
        if not k.get("baglanti") and bag:
            ek["baglanti"] = bag["kod"] if kod else bag["site"] if k.get("tur") == "site" else bag["diger"]
        if not k.get("sektorler") and raf:
            ek["sektorler"] = list(dict.fromkeys(s for e in k.get("etiketler") or [] for s in raf.get(str(e), [])))
        if k.get("ucretsiz") is None and kod and not k.get("yalniz_baglan") and k.get("tur") != "hazir_varlik":
            ek["ucretsiz"] = True
        out.append({**k, **ek} if ek else k)
    return out


def hazir_varlik(kartlar: list[dict[str, Any]], metin: str) -> list[dict[str, Any]]:
    """U3 step zero: ready-asset sources whose asset words meet the step's words (stemmed, whole tokens), at most
    HAZIR_EN_COK. A broken or unknown licence is never offered: a ready asset is only "0 TL" when we may use it."""
    q = kokler(metin)
    return [
        k
        for k in kartlar
        if k.get("tur") == HAZIR
        and k.get("lisans")
        and not k.get("lisans_bozuk")
        and q & kokler(" ".join(str(w) for w in k.get("varlik") or []), parcali=False)
    ][:HAZIR_EN_COK]


def etiketle(kartlar: list[dict[str, Any]], sozluk: dict[str, Any]) -> list[dict[str, Any]]:
    """Step-vocabulary tags on the cards (copies; the input is not changed):
    kart: {card id: [tags]} as written, es_anlam: {tag: [TR/EN words]} where a card whose name, kind, input, output
    or tags hold one of the words (at a word start) gets the tag. So a step tag 'altyazi' finds 'subtitle' tools."""
    elle = {str(i): [str(t) for t in v] for i, v in (sozluk.get("kart") or {}).items() if isinstance(v, list)}
    es = {
        str(t): [anahtar(str(w)) for w in v] for t, v in (sozluk.get("es_anlam") or {}).items() if isinstance(v, list)
    }
    out = []
    for k in kartlar:
        govde = " " + re.sub(r"[^a-z0-9]+", " ", _govde(k)) + " "
        ek = [*elle.get(str(k.get("id")), [])]
        ek += [t for t, sozler in es.items() if any(" " + re.sub(r"[^a-z0-9]+", " ", w) in govde for w in sozler)]
        etk = list(k.get("etiketler") or [])
        out.append({**k, "etiketler": etk + [t for t in dict.fromkeys(ek) if t not in etk]})
    return out


# Turkish case, possessive and plural endings on folded words, longest first (a small stemmer, not a dictionary)
_EK_LISTE = "lari leri lar ler nin nun in un si su yi yu ya ye da de ta te dan den tan ten i u a e"
_EKLER = tuple(sorted(_EK_LISTE.split(), key=len, reverse=True))
_YUMUSAMA = {"g": "k", "b": "p", "d": "t"}  # muzig(i) -> muzik, kod(u) -> kot: both sides meet at the hard form
KISA_ETIKET = 3  # a tag shorter than this only matches a card that carries exactly that tag ("x", "3d")
_SOZ = re.compile(r"[a-z0-9][a-z0-9.+-]*")  # a hyphenated compound is one token: "ses-muzik" is not "muzik"


@lru_cache(maxsize=65536)
def kok(w: str) -> str:
    """Stem of one folded word: up to two endings off while 3+ letters stay, then the softened last consonant back
    (muzigi -> muzik, reklamlar -> reklam, videosu -> video). The same on both sides, so it only has to agree."""
    for _ in range(2):
        e = next((e for e in _EKLER if w.endswith(e) and len(w) - len(e) >= 3), "")
        if not e:
            break
        w = w[: -len(e)]
    return w[:-1] + _YUMUSAMA[w[-1]] if w and w[-1] in _YUMUSAMA else w


@lru_cache(maxsize=8192)
def kokler(metin: str, parcali: bool = True) -> frozenset[str]:
    """Stemmed tokens of a text; parcali also adds the parts of a compound ("mevzuat-mcp" -> mevzuat, mcp) for
    words of a request. Tags never use the parts (etiket_tutar)."""
    out = set()
    for w in _SOZ.findall(anahtar(metin)):
        w = w.strip(".+-")
        out.add(kok(w))
        if parcali and "-" in w:
            out.update(kok(x) for x in w.split("-") if len(x) >= KISA_ETIKET)
    return frozenset(out)


def _sozler(metin: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9][a-z0-9.+-]{2,}", anahtar(metin)) if w not in _DUR and not w.isdigit()]


def _govde(k: dict[str, Any]) -> str:
    parca = [k.get(f) for f in ("ad", "tur", "girdi", "cikti")] + [*k.get("etiketler", []), *k.get("sektorler", [])]
    return " ".join(str(p) for p in parca if p)


def etiket_tutar(e: str, k: dict[str, Any], govde: frozenset[str]) -> bool:
    """A tag matches a whole token of the card (stemmed); a short tag only matches the card's own tag list."""
    e_ = anahtar(e).strip()
    if len(e_) < KISA_ETIKET:
        return e_ in {anahtar(str(x)).strip() for x in [*k.get("etiketler", []), *k.get("sektorler", [])]}
    return kok(e_) in govde


def puan(k: dict[str, Any], sozler: list[str], etiketler: list[str], sektor: str, asama: str) -> int:
    """Whole-token match on stemmed words (never inside a word): name hits and tag hits weigh 3, body hits 1."""
    govde, ad = kokler(_govde(k)), kokler(str(k.get("ad", "")).split(":")[0].split(" (")[0])  # the name, not its gloss
    q = {kok(w) for w in sozler}
    adda, govdede = len(q & ad), len(q & govde)
    butun = kokler(_govde(k), parcali=False)
    etk = sum(1 for e in etiketler if etiket_tutar(e, k, butun))
    # a request word that is one of the card's tags names the work ("altyazi ekle"), so it weighs like a step tag
    etk += len(q & kokler(" ".join(map(str, k.get("etiketler", []))), parcali=False) - ad)
    ayni_sektor = bool(sektor) and anahtar(sektor) in {anahtar(x) for x in k.get("sektorler", [])}
    if not (etk or adda or govdede >= 2 or (govdede and ayni_sektor)):
        return 0  # one common word in a description is noise; sector and stage only sharpen a real match
    return 3 * etk + 3 * adda + govdede + 2 * ayni_sektor + (1 if asama and asama in k.get("asamalar", []) else 0)


def kanit_derecesi(k: dict[str, Any]) -> int:
    """How strong a card's evidence is: A (measured result) 3, B 2, C 1, a knowledge-base note or none 0."""
    return max((KANIT.get(str(s), 0) for s in k.get("kaynak") or []), default=0)


KANIT = {"A": 3, "B": 2, "C": 1}


def sec(
    kartlar: list[dict[str, Any]],
    metin: str,
    etiketler: list[str] | None = None,
    sektorler: list[str] | None = None,
    asama: str = "",
    kanit: dict[str, float] | None = None,
    ayar: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    """Up to EN_COK cards for one step, best first (#455: evidence before convenience): cards the top examples of
    the quality bar board used (``kanit``: card id -> weight, rota_shared.cita.kanit_agirligi), then a stronger
    match, then stronger evidence, then free, copyable, fresher. Board evidence only re-ranks cards that already
    match the step (words, tags, sector); it never adds an unrelated card (audit Tur 13: every step of the video
    pack, "niyet" and "olcum" too, got CapCut, Seedance and ElevenLabs). Archived or licence-broken cards are never
    offered. Fewer than EN_AZ means the map knows no more.
    ayar: {card id: points} from the run log (rota_shared.kosu.ogren); like the board evidence it moves a matching
    card, never adds one."""
    sozler = _sozler(metin)
    etk = [e for e in etiketler or [] if e.strip()]
    skt = [s for s in sektorler or [] if s.strip()] or [""]
    kanit = kanit or {}
    aday = []
    for k in kartlar:
        if (
            k.get("arsivli") is True or k.get("lisans_bozuk") or k.get("kurulmaz") is True
        ):  # info cards: never a step tool
            continue
        p = max(puan(k, sozler, etk, s, asama) for s in skt)
        if p > 0:
            aday.append((p + (ayar or {}).get(str(k.get("id")), 0.0), k))
    aday.sort(
        key=lambda t: (
            -kanit.get(str(t[1].get("id")), 0.0),
            -t[0],
            -kanit_derecesi(t[1]),
            t[1].get("ucretsiz") is not True,
            bool(t[1].get("yalniz_baglan")),
            -int(str(t[1].get("son_push") or "0")[:10].replace("-", "") or 0),  # fresher first, unknown last
            str(t[1].get("ad", "")),
        )
    )
    return [k for _, k in hafif_once(aday, kanit)[:EN_COK]]


def baglam(k: dict[str, Any]) -> dict[str, int] | None:
    """A card's measured context cost {arac?, bayt, govde?} (U5), or None when nobody measured it."""
    b = k.get("baglam")
    if not isinstance(b, dict) or not isinstance(b.get("bayt"), int) or isinstance(b.get("bayt"), bool):
        return None
    out = {"bayt": max(0, int(b["bayt"]))}
    for f in ("arac", "govde"):
        if isinstance(b.get(f), int) and not isinstance(b.get(f), bool):
            out[f] = max(0, int(b[f]))
    return out


def _tur(k: dict[str, Any]) -> str:
    t = anahtar(str(k.get("tur") or ""))
    return "mcp" if "mcp" in t and "beceri" not in t else "beceri" if "beceri" in t and "mcp" not in t else ""


def hafif_once(aday: list[tuple[float, dict[str, Any]]], kanit: dict[str, float]) -> list[tuple[float, dict[str, Any]]]:
    """U5: a skill that matches the step exactly as well (same board evidence, same points) and is measured lighter
    goes right before a measured MCP. Unmeasured cards keep their place: lighter is known only when both are measured.
    """
    out = list(aday)
    i = 0
    while i < len(out):
        p, k = out[i]
        b = (baglam(k) or {}).get("bayt")
        if _tur(k) == "mcp" and b is not None:
            esit = (kanit.get(str(k.get("id")), 0.0), p)
            for j in range(i + 1, len(out)):
                q, c = out[j]
                bc = (baglam(c) or {}).get("bayt")
                if (kanit.get(str(c.get("id")), 0.0), q) == esit and _tur(c) == "beceri" and bc is not None and bc < b:
                    out.insert(i, out.pop(j))
                    break
        i += 1
    return out
