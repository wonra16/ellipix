"""Lessons hand-over (#142 "48 h lesson moves to the next job", #383 project memory; #413: written, never carried).

When a project closes (worked / did not work / archived) its lessons are written once to bilgi/dersler/<key>.md, the
folder the Knowledge screen already lists: the result note, the closing reasons, and the project's own .rota/
hand-over card (DEVIR.md, denendi.md) when the project folder has one. When a similar job is open and still near its
start, those lessons are offered on its page; the person takes one in (it becomes a project note the agent reads)
or skips it. Nothing is applied by itself. "Similar" = shared word stems in name, goal and feeling; no model.
"""

from __future__ import annotations

import os
import re
import unicodedata
from datetime import date
from typing import Any

ROUTE = "/api/v2/ders-devri"  # ADR 0002: GET ?proje= offers, POST {proje, ders, karar} takes or skips
KAPALI = ("tuttu", "tutmadi", "arsiv")
MAX_MADDE = 12
STOP = frozenset(
    "icin ile olan gibi daha icin bir iki uc veya ama hem kendi yeni proje projesi isi and the for with from this that"
    " your into".split()
)
_TR = str.maketrans("\u0131\u0130\u015f\u015e\u011f\u011e\u00fc\u00dc\u00f6\u00d6\u00e7\u00c7", "iIsSgGuUoOcC")
_LBL = {
    "tr": ("Ders", "Proje", "Sonu\u00e7", "Kapan\u0131\u015f nedeni", "Denendi, olmad\u0131", "Devir notu"),
    "en": ("Lesson", "Project", "Result", "Closing reason", "Tried, did not work", "Hand-over note"),
}


def key(pid: str) -> str:
    return re.sub(r"[^a-z0-9-]", "", re.sub(r"^p-", "", str(pid)))


def kokler(text: str) -> set[str]:
    """Word stems: folded, words of 4+ letters, first 5 letters (Turkish suffixes: kampanyasi ~ kampanya)."""
    t = unicodedata.normalize("NFKC", str(text)).translate(_TR).casefold()
    return {w[:5] for w in re.findall(r"[a-z0-9]{4,}", t) if w not in STOP}


def _bullets(path: str, n: int = 6) -> list[str]:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = [ln.strip()[2:].strip() for ln in f if ln.strip().startswith(("- ", "* "))]
    except OSError:
        return []
    return [x[:300] for x in lines if x][-n:]


def maddeler(dpath: Any, p: dict[str, Any], lang: str = "tr") -> list[str]:
    L = _LBL.get(lang, _LBL["tr"])
    out: list[str] = []
    if p.get("sonuc_notu"):
        out.append(f"{L[2]}: {str(p['sonuc_notu'])[:400]}")
    son = p.get("sonlandirma") or {}
    if son.get("sebepler") or son.get("not"):
        out.append(
            f"{L[3]}: " + "; ".join([*map(str, son.get("sebepler") or []), str(son.get("not") or "")]).strip("; ")
        )
    rota = dpath("projeler", key(p.get("id", "")), ".rota")
    out += [f"{L[4]}: {x}" for x in _bullets(os.path.join(rota, "denendi.md"))]
    out += [f"{L[5]}: {x}" for x in _bullets(os.path.join(rota, "DEVIR.md"))]
    return out[:MAX_MADDE]


def yaz(dpath: Any, p: dict[str, Any], lang: str = "tr") -> str | None:
    """Write the closed project's lesson file once (an existing file is never overwritten: the person may have edited
    it). Returns the file name, or None when there is nothing to say or it exists."""
    items = maddeler(dpath, p, lang)
    name = key(p.get("id", "")) + ".md"
    path = dpath("bilgi", "dersler", name)
    if not items or not key(p.get("id", "")) or os.path.exists(path):
        return None
    L = _LBL.get(lang, _LBL["tr"])
    text = "\n".join(
        [
            f"# {L[0]}: {p.get('ad', '')}",
            "",
            f"**Durum:** {L[0]}",
            f"**{L[1]}:** {p.get('id', '')}",
            f"**{L[2]}:** {p.get('durum', '')} \u00b7 {date.today().isoformat()}",
            f"**Etiketler:** {' '.join(sorted(kokler(' '.join(str(p.get(k) or '') for k in ('ad', 'amac', 'his')))))}",
            "",
            *[f"- {x}" for x in items],
            "",
        ]
    )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return name


def oku(path: str) -> dict[str, Any]:
    title, proje, bul = os.path.basename(path), "", []
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            s = ln.strip()
            if s.startswith("# ") and title == os.path.basename(path):
                title = s[2:].strip()
            m = re.match(r"\*\*(Proje|Project):\*\*\s*(\S+)", s)
            if m:
                proje = m.group(2)
            if s.startswith(("- ", "* ")):
                bul.append(s[2:].strip()[:300])
    return {"ad": os.path.basename(path), "baslik": title, "proje": proje, "maddeler": bul[:MAX_MADDE]}


def baslangicta(p: dict[str, Any]) -> bool:
    """Still near its start: open, and at most one step done or stage 3 at most."""
    if p.get("durum") in KAPALI:
        return False
    done = sum(1 for a in p.get("adimlar") or [] if isinstance(a, dict) and a.get("yapildi"))
    return done <= 1 or int(p.get("asama") or 1) <= 3


def oner(dpath: Any, p: dict[str, Any], n: int = 3) -> list[dict[str, Any]]:
    """Lessons of other, closed jobs that share word stems with this one; the decided ones are left out."""
    if not baslangicta(p):
        return []
    mine = kokler(" ".join(str(p.get(k) or "") for k in ("ad", "amac", "his")))
    decided = set((p.get("ders_devri") or {}).get("alinan") or []) | set(
        (p.get("ders_devri") or {}).get("gecilen") or []
    )
    folder = dpath("bilgi", "dersler")
    scored = []
    if mine and os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            if not name.endswith(".md") or name.startswith("_") or name in decided:
                continue
            d = oku(os.path.join(folder, name))
            if d["proje"] == p.get("id") or not d["maddeler"]:
                continue
            with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as f:
                ortak = mine & kokler(f.read())
            if ortak:
                scored.append((len(ortak), name, {**d, "ortak": sorted(ortak)[:6]}))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [d for _, _, d in scored[:n]]


def karar(p: dict[str, Any], name: str, take: bool) -> None:
    box = p.setdefault("ders_devri", {})
    lst = box.setdefault("alinan" if take else "gecilen", [])
    if name not in lst:
        lst.append(name)


def al(dpath: Any, p: dict[str, Any], req: dict[str, Any], stamp: str) -> tuple[str, bool]:
    """POST ROUTE: the person takes an offered lesson into this job (a project note the agent reads) or skips it."""
    name = os.path.basename(str(req.get("ders") or ""))
    path = dpath("bilgi", "dersler", name)
    if not name.endswith(".md") or not os.path.isfile(path):
        raise KeyError("ders")
    take = req.get("karar") == "al"
    karar(p, name, take)
    if take:
        d = oku(path)
        text = "\n".join([d["baslik"], *("- " + x for x in d["maddeler"])])
        p.setdefault("notlar", []).append({"tarih": stamp, "yazan": "sen", "metin": text[:3000], "tur": "ders"})
    return name, take


if __name__ == "__main__":  # self-check: python -I apps/desk/pano_core/ders_devri.py
    assert "kampa" in kokler("Ramazan kampanyas\u0131") and "kampa" in kokler("Bayram kampanyas\u0131 videosu")
    assert not kokler("ve ile bir")
    assert baslangicta({"durum": "yapiliyor", "adimlar": []}) and not baslangicta({"durum": "tuttu"})
    print("ok")
