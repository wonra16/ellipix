"""Team template (Paperclip gap 4): a workspace's roles, skills and routines in one file, to carry to another team.

- Export (``GET /api/v2/ekip-sablonu``) keeps only listed fields; keys, addresses, connection ids and run history
  never leave. Known formats are masked (``_temiz``): e-mail, phone (Turkish, E.164 / +.., 00.., (area) ...),
  IBAN of any country, card-like digit runs, TR ID, user paths, API keys and ``token=`` style secrets.
- Names, health details and the like cannot be found reliably, so free-text fields (``aciklama``, ``gorev``) stay
  out unless the person ticks to include them (``serbest=1``); then they are masked like the rest. The screen says
  this plainly (audit DENETIM-25EKI-TUR9 #6): no promise that a file has no personal details.
- Import (``POST /api/v2/ekip-sablonu``) is the person's act. It only adds what is missing (same name = already
  there), never overwrites; imported agents arrive without a key ("eklendi", connect them after) and imported
  routines arrive switched off.
"""

from __future__ import annotations

import re
from typing import Any

from pano_core import onarim
from pano_core.ajanlar import CLASS_RANK, PERSONAL, PROVIDERS, ROLE_IDS
from pano_core.ayarlar import opened_masteries
from pano_core.kart import Hata, degistir, insan_sart, oku, olay, yeni_id, zaman, zarf

SURUM = 1
AGENT_FIELDS = ("ad", "rol", "saglayici", "model", "sinif")
ROUTINE_FIELDS = ("ad", "baslik", "gorev", "saat", "siklik", "grup", "sira", "aciklama")
FREE_TEXT = ("gorev", "aciklama")  # may hold names or health details: out unless the person includes them
MAX_ITEMS = 50
NAME_RE = re.compile(r"^[\w .:-]{1,60}$")


MASKS = (  # order matters: secrets and IBAN before the digit-run rules eat their digits
    re.compile(r"(?i)\b(?:token|secret|password|passwd|sifre|api[_-]?key|access[_-]?key)\s*[=:]\s*\S+"),
    re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){2,7}(?:\s?[A-Z0-9]{1,4})?\b"),  # IBAN, any country
    re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"),  # card numbers and other long digit runs
    re.compile(r"(?<![\w+])(?:\+|00)[1-9][\d\s().-]{6,18}\d"),  # international: +44 20 7946 0958, 0049 ...
    re.compile(r"\(\d{2,5}\)[\s.-]?\d[\d\s.-]{4,12}\d"),  # (415) 555-2671
    re.compile(r"(?<![\w.:-])0\d{2,4}[\s./-]?\d{3,4}[\s.-]?\d{2,4}(?![\w.:-])"),  # national with trunk 0
)


def maskele(v: str) -> str:
    """Mask known personal-data and secret formats (names and health details are not findable this way)."""
    v = PERSONAL.sub("<gizli>", onarim.maskele(v))
    for rx in MASKS:
        v = rx.sub("<gizli>", v)
    return v


def _temiz(v: Any) -> Any:
    """Mask personal data and secrets inside a kept value."""
    if isinstance(v, str):
        return maskele(v)[:2000]
    return v if isinstance(v, (int, float, bool)) or v is None else None


def _sec(x: dict[str, Any], fields: tuple[str, ...]) -> dict[str, Any]:
    return {k: _temiz(x[k]) for k in fields if k in x and _temiz(x[k]) not in (None, "")}


def _rutinler(store: Any) -> list[dict[str, Any]]:
    raw = oku(store, "rutinler", [])
    rows = raw.get("rutinler") or [] if isinstance(raw, dict) else raw  # the desk keeps {"rutinler": [...]}
    return [r for r in rows if isinstance(r, dict)]


def disa(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/ekip-sablonu[?serbest=1]: the template file; free-text fields only when the person asks."""
    read = lambda k, bos: oku(store, k, bos)  # noqa: E731 - opened_masteries takes a reader
    free = str(req.get("serbest", "")).lower() in ("1", "true")
    rfields = ROUTINE_FIELDS if free else tuple(f for f in ROUTINE_FIELDS if f not in FREE_TEXT)
    return zarf(
        {
            "ellipix_ekip_sablonu": SURUM,
            "roller": [_sec(a, AGENT_FIELDS) for a in oku(store, "ajanlar", [])][:MAX_ITEMS],
            "beceriler": sorted(opened_masteries(read))[:MAX_ITEMS],
            "rutinler": [_sec(r, rfields) for r in _rutinler(store)][:MAX_ITEMS],
            "serbest_metin": free,
        }
    )


def _ad(x: dict[str, Any]) -> str:
    return str(x.get("ad") or x.get("baslik") or x.get("gorev") or "").strip().lower()


def ice(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/ekip-sablonu {sablon}: add what the template has and this workspace lacks."""
    insan_sart(actor, "import a team template")
    s = req.get("sablon")
    # a file saved before the rename carries rotahq_ekip_sablonu
    if not isinstance(s, dict) or SURUM not in (s.get("ellipix_ekip_sablonu"), s.get("rotahq_ekip_sablonu")):
        raise Hata("INVALID_INPUT", "This is not an Ellipix team template file.", field="sablon")
    lists = {k: s.get(k) or [] for k in ("roller", "beceriler", "rutinler")}
    if any(not isinstance(v, list) or len(v) > MAX_ITEMS for v in lists.values()):
        raise Hata("INVALID_INPUT", f"Each list holds at most {MAX_ITEMS} items.", field="sablon")
    added = {"roller": 0, "beceriler": 0, "rutinler": 0}

    def ajanlar(L: list[dict[str, Any]]) -> None:
        have = {_ad(a) for a in L}
        for r in lists["roller"]:
            a = _sec(r, AGENT_FIELDS) if isinstance(r, dict) else {}
            if not a.get("ad") or not NAME_RE.match(str(a["ad"])) or _ad(a) in have:
                continue
            if a.get("saglayici") not in PROVIDERS or (a.get("rol") and a["rol"] not in ROLE_IDS):
                continue
            if a.get("rol") == "gizli" and a["saglayici"] != "yerel":
                continue  # private work stays on a local model, a template cannot change that
            a["sinif"] = a.get("sinif") if a.get("sinif") in CLASS_RANK else "orta"
            L.append({"id": yeni_id("agt", 8), "tarih": zaman(), "durum": "eklendi", "anahtar_var": False, **a})
            have.add(_ad(a))
            added["roller"] += 1

    def ayar(d: dict[str, Any]) -> None:
        own = list(d.get("ustaliklar") or [])
        for n in lists["beceriler"]:
            if isinstance(n, str) and NAME_RE.match(n) and n not in own:
                own.append(n)
                added["beceriler"] += 1
        d["ustaliklar"] = own

    degistir(store, "ajanlar", [], ajanlar)
    degistir(store, "ayarlar_v2", {}, ayar)

    def rutin(raw: Any) -> None:
        L = raw.setdefault("rutinler", []) if isinstance(raw, dict) else raw  # the desk keeps {"rutinler": [...]}
        have = {_ad(r) for r in L if isinstance(r, dict)}
        for r in lists["rutinler"]:
            x = _sec(r, ROUTINE_FIELDS) if isinstance(r, dict) else {}
            if not _ad(x) or _ad(x) in have:
                continue
            L.append({"id": yeni_id("rtn", 8), **x, "aktif": False, "kaynak": "ekip_sablonu"})
            have.add(_ad(x))
            added["rutinler"] += 1

    if lists["rutinler"]:
        degistir(store, "rutinler", [], rutin)
    olay(store, actor, "ekip_sablonu", "ice", ", ".join(f"{k}={v}" for k, v in added.items()))
    return zarf({"eklenen": added})


ROUTES = {("GET", "/api/v2/ekip-sablonu"): disa, ("POST", "/api/v2/ekip-sablonu"): ice}
