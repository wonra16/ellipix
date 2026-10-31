"""Mastery pack format 2 (``packages/ustalik/<name>/paket.json``): dogrula(pack) -> problems, yukle(root) -> packs.

The optional cita block (#455 U8) is the quality bar board: rota_shared.cita. The optional yonetmen block (Tur 15 U4)
is the measured director card (inputs asked first, exact settings, bible, house rules checked by ev_kurali_denetle);
olcu_karti (U12) is the content measure card; prompts and takes are logged by pano_core.kok_harita.
The shape lives in schemas/paket.v2.schema.json (walked by delivery.walk, the subset this package already uses); the
rules a schema cannot say live here: all 8 stages have a step, step ids are unique, every gate a step names exists,
the recommended option is inside the list, a code gate's script is inside the pack. A pack with any problem is not
loaded: the person sees why, in plain Turkish (i18n ``paket.*``). The pack sits next to its mastery's SKILL.md, so the
licence gate (opened_masteries) that opens the mastery opens its pack too.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from rota_shared import delivery, i18n

SCHEMA: dict[str, Any] = json.loads(
    (Path(__file__).parent / "schemas" / "paket.v2.schema.json").read_text(encoding="utf-8")
)
ASAMALAR: tuple[str, ...] = tuple(SCHEMA["$defs"]["adim"]["properties"]["asama"]["enum"])
GOSTERILEN_SORU = 3
# T16 (#415 G-06, #451, #457): an installed desk carries each pack's running parts (paket.json, scripts as bytecode,
# the data files they read) but not its method text (SKILL.md, references, exams). The installer writes this marker
# into packages/ustalik; a folder with it is checked as an installed pack (no SKILL.md, a gate script may be .pyc).
KURULUM = "KURULUM.json"
# the director card settings each medium must state (audit wave 2 #6: a documentary, photo or podcast pack has no
# particles or bpm); anything else the card states is checked by the schema but not required
ORTAM_AYARLARI: dict[str, tuple[str, ...]] = {
    "video": ("cozunurluk", "fps", "sure_sn", "renkler", "kamera"),
    "ses": ("sure_sn",),
    "foto": ("cozunurluk", "renkler", "kamera"),
}

TASLAK_SEKTOR = {"hukuk", "muhasebe"}  # M15: what these packs make stays a draft until the expert reads it


def _say(locale: str) -> Any:
    def say(code: str, path: str, **kw: Any) -> str:
        key = f"paket.type.{kw['t']}" if code == "type" else f"paket.{code}"
        v = ", ".join(map(str, kw["v"])) if isinstance(kw.get("v"), list) else str(kw.get("v", ""))
        return i18n.t(key, locale, yer=path.removeprefix("$."), v=v)

    return say


def betik_yolu(klasor: Path, betik: str) -> Path | None:
    """A pack script inside its pack: the source in a repository, the bytecode beside it in an installed desk."""
    kok = klasor.resolve()
    yol = (klasor / betik).resolve()
    if not yol.is_relative_to(kok):  # a gate never runs a file outside its pack
        return None
    for aday in (yol, yol.with_suffix(".pyc")) if yol.suffix == ".py" else (yol,):
        if aday.is_file():
            return aday
    return None


def kurulu_mu(kok: Path) -> bool:
    return (kok / KURULUM).is_file()


def dogrula(paket: Any, klasor: Path | None = None, locale: str = "tr", kurulu: bool = False) -> list[str]:
    """Every problem of one pack as a sentence; empty means it loads. ``klasor`` adds the folder checks."""
    out: list[str] = []
    delivery.walk(paket, SCHEMA, "$", out, SCHEMA, _say(locale))
    if not isinstance(paket, dict):
        return out
    adimlar = [a for a in paket.get("adimlar") or [] if isinstance(a, dict)]
    eksik = [s for s in ASAMALAR if s not in {a.get("asama") for a in adimlar}]
    if eksik:
        out.append(i18n.t("paket.asama_eksik", locale, liste=", ".join(eksik)))
    ids = [str(a.get("id")) for a in adimlar]
    out.extend(i18n.t("paket.adim_tekrar", locale, id=i) for i in sorted({i for i in ids if ids.count(i) > 1}))
    if set(paket.get("sektorler") or []) & TASLAK_SEKTOR and not str(paket.get("taslak_etiketi") or "").strip():
        out.append(i18n.t("paket.taslak_yok", locale))
    kapilar = {str(k.get("id")): k for k in paket.get("kapilar") or [] if isinstance(k, dict)}
    for a in adimlar:
        for k in a.get("kapilar") or []:
            if k not in kapilar:
                out.append(i18n.t("paket.kapi_yok", locale, adim=str(a.get("id")), kapi=str(k)))
    for q in paket.get("sorular") or []:
        if isinstance(q, dict) and isinstance(q.get("onerilen"), int) and isinstance(q.get("secenekler"), list):
            if q["onerilen"] >= len(q["secenekler"]):
                out.append(i18n.t("paket.onerilen", locale, id=str(q.get("id")), n=str(q["onerilen"])))
    cita = paket.get("cita")
    for i, k in enumerate(cita.get("kaynaklar") or [] if isinstance(cita, dict) else []):
        if (
            isinstance(k, dict)
            and k.get("tur") == "url"
            and not str(k.get("sorgu", "")).startswith(("http://", "https://"))
        ):
            out.append(i18n.t("paket.cita_url", locale, i=str(i)))
    out.extend(_yonetmen(paket, locale))
    for a in adimlar:
        bk = a.get("bitti_kaniti")
        if isinstance(bk, dict):
            out.extend(i18n.t("paket.kanit_bozuk", locale, adim=str(a.get("id")), alan=s) for s in kanit_sorunlari(bk))
    if klasor is not None:
        if paket.get("ad") != klasor.name:
            out.append(i18n.t("paket.ad_klasor", locale, ad=str(paket.get("ad")), klasor=klasor.name))
        if not kurulu and not (klasor / "SKILL.md").is_file():  # the method stays on the server in an install
            out.append(i18n.t("paket.skill_yok", locale))
        for k in kapilar.values():
            betik = k.get("betik")
            if isinstance(betik, str):
                if betik_yolu(klasor, betik) is None:
                    out.append(i18n.t("paket.betik_yok", locale, kapi=str(k.get("id")), betik=betik))
    return out


def _yonetmen(paket: dict[str, Any], locale: str) -> list[str]:
    """Director card (U4) and content measure card (U12) rules the schema cannot say."""

    def d(x: Any) -> dict[str, Any]:  # the schema already reported a wrong type; here it only must not crash
        return x if isinstance(x, dict) else {}

    out: list[str] = []
    y = d(paket.get("yonetmen"))
    for alan in ("girdiler", "ev_kurallari"):
        ids = [str(x.get("id")) for x in y.get(alan) or [] if isinstance(x, dict)]
        out.extend(
            i18n.t("paket.kimlik_tekrar", locale, yer=f"yonetmen.{alan}", id=i)
            for i in sorted({i for i in ids if ids.count(i) > 1})
        )
    ayarlar = d(y.get("ayarlar"))
    for alan in ORTAM_AYARLARI.get(str(y.get("ortam")), ()):
        if alan not in ayarlar:
            out.append(i18n.t("paket.ortam_ayar", locale, ortam=str(y["ortam"]), alan=alan))
    sure = d(ayarlar.get("sure_sn"))
    if isinstance(sure.get("en_az"), int) and isinstance(sure.get("en_cok"), int) and sure["en_az"] > sure["en_cok"]:
        out.append(i18n.t("paket.sure_ters", locale, en_az=str(sure["en_az"]), en_cok=str(sure["en_cok"])))
    istenen = d(d(paket.get("olcu_karti")).get("karakter")).get("onerilen")
    if isinstance(istenen, int):
        var = len(d(d(y.get("bible")).get("karakterler")))
        if var < istenen:
            out.append(i18n.t("paket.karakter_az", locale, n=str(istenen), var=str(var)))
    return out


KANIT_SINIR = 2 * 1024 * 1024  # a done-evidence file bigger than this is not read for its text
KANIT_EN_COK = 200  # files a pattern may match before the search stops


def _kalip_gecerli(kalip: Any) -> bool:
    """A file pattern stays inside the project folder: relative, no parent step, no drive, forward slashes."""
    k = str(kalip)
    return bool(k.strip()) and not k.startswith("/") and "\\" not in k and ":" not in k and ".." not in k.split("/")


def kanit_sorunlari(bk: dict[str, Any]) -> list[str]:
    """The fields of one done-evidence block (bitti_kaniti, d5) code cannot use."""
    out: list[str] = [alan for alan in ("dosya", "rapor") if alan in bk and not _kalip_gecerli(bk[alan])]
    if "icerik" in bk:
        try:
            re.compile(str(bk["icerik"]))
        except re.error:
            out.append("icerik")
    return out


def _eslesen(klasor: Path, kalip: str) -> list[Path]:
    kok = klasor.resolve()
    out = []
    for f in sorted(klasor.glob(kalip))[:KANIT_EN_COK]:
        if f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(kok):  # a link never carries evidence
            out.append(f)
    return out


def kanit_bak(bk: dict[str, Any], klasor: Path | None) -> dict[str, Any]:
    """d5 (after CCGS's workflow catalog: a step is done when its file says so): does the project folder show this
    step's done evidence? {"var": bool | None, "dosyalar": [...], "rapor": path | None, "neden": code | None}.
    var None: no folder or an unusable block, so nothing can be said. A delivery try report (rapor) is optional
    evidence: absent changes nothing; present, its own failing verdict (rapor_kaldi) counts against and its path
    is named."""
    out: dict[str, Any] = {"var": None, "dosyalar": [], "rapor": None, "neden": None}
    if klasor is None or not klasor.is_dir() or kanit_sorunlari(bk) or "dosya" not in bk:
        return out
    dosyalar = _eslesen(klasor, str(bk["dosya"]))
    out["dosyalar"] = [f.relative_to(klasor).as_posix() for f in dosyalar]
    if not dosyalar:
        return out | {"var": False, "neden": "dosya_yok"}
    if "icerik" in bk:
        desen = re.compile(str(bk["icerik"]), re.M)
        if not any(desen.search(_metin(f) or "") for f in dosyalar):
            return out | {"var": False, "neden": "icerik_yok"}
    raporlar = _eslesen(klasor, str(bk["rapor"])) if "rapor" in bk else []
    if raporlar:  # the last by name: dated report names (teslim-dene-2026-10-27.json) sort oldest first
        f = raporlar[-1]
        out["rapor"] = f.relative_to(klasor).as_posix()
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return out | {"var": False, "neden": "rapor_okunamadi"}
        if isinstance(r, dict) and rapor_kaldi(r):
            return out | {"var": False, "neden": "rapor_kaldi"}
    return out | {"var": True}


def rapor_kaldi(r: dict[str, Any]) -> bool:
    """A report's own verdict says not done: ``gecti: false`` (a delivery try), ``sonuc`` kaldi / eksik / yapilamadi
    (the desk's delivery report, teslim-raporu.json) or a non-empty ``hatalar`` list (a pack script's gate report)."""
    return r.get("gecti") is False or r.get("sonuc") in ("kaldi", "eksik", "yapilamadi") or bool(r.get("hatalar"))


def _metin(f: Path) -> str | None:
    try:
        return f.read_text(encoding="utf-8") if f.stat().st_size <= KANIT_SINIR else None
    except (OSError, UnicodeDecodeError):
        return None


def ev_kurali_denetle(kurallar: Any, istem: str) -> list[str]:
    """Ids of the house rules (director card ``ev_kurallari``) a prompt breaks: a ``yasak`` phrase appears or a
    ``zorunlu`` phrase is missing, case-insensitive. Empty means the prompt follows every rule; no model (#450)."""
    metin = istem.casefold()
    bozuk = []
    for k in kurallar or []:
        yasak = any(str(w).casefold() in metin for w in k.get("yasak") or [])
        eksik = any(str(w).casefold() not in metin for w in k.get("zorunlu") or [])
        if yasak or eksik:
            bozuk.append(str(k.get("id")))
    return bozuk


def yukle(kok: Path, locale: str = "tr") -> tuple[dict[str, dict[str, Any]], dict[str, list[str]]]:
    """(packs that load, {folder: problems} of those that do not) for every ``kok/<name>/paket.json``."""
    paketler: dict[str, dict[str, Any]] = {}
    hatalar: dict[str, list[str]] = {}
    kurulu = kurulu_mu(kok)
    for f in sorted(kok.glob("*/paket.json")) if kok.is_dir() else []:
        try:
            p = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            hatalar[f.parent.name] = [i18n.t("paket.okunamadi", locale, neden=str(e)[:200])]
            continue
        sorun = dogrula(p, f.parent, locale, kurulu)
        if sorun:
            hatalar[f.parent.name] = sorun
        else:
            paketler[p["ad"]] = p
    return paketler, hatalar


def sorular(paket: dict[str, Any], n: int = GOSTERILEN_SORU) -> list[dict[str, Any]]:
    """The questions a person is shown: the first n (three, or the care level's netlestirme_sorusu)."""
    return [dict(q) for q in paket["sorular"][:n]]


KAPI_ALANLARI = ("id", "ad", "tur")
YONTEM_ALANLARI = ("sinav", "lisans_notu")  # method side: stays on the server (#415)


def kapi_verisi(paket: dict[str, Any]) -> dict[str, Any]:
    """G-06: the door data a desk needs to plan with a pack (questions, stages, gate names, measure, delivery); the
    method parts (gate scripts and their descriptions, the exam, the licence note) stay on the server."""
    out = {k: v for k, v in paket.items() if k not in YONTEM_ALANLARI}
    out["kapilar"] = [{f: k[f] for f in KAPI_ALANLARI} for k in paket.get("kapilar") or []]
    return out


def teslim_kapisi(paket: dict[str, Any], gorsel_sayisi: int, locale: str = "tr") -> str | None:
    """None when the delivery passes; the reason when the pack wants visuals and there are none (#451)."""
    if paket["teslim"]["gorsel_zorunlu"] and gorsel_sayisi < 1:
        return i18n.t("paket.gorsel_yok", locale)
    return None
