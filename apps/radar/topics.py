"""Followed topics and source states (port of the owner's topic tool, same file format: <veri>/konular.json).

A stopped or cancelled topic is really skipped: the scan does not read a closed source, drops a find that touches a
closed topic, and discovery can never add it back. Nothing is deleted; every change keeps its history
(who, when, why) and a line in <veri>/degisiklikler.jsonl.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from typing import Any

import paths

STATES = ("aktif", "durduruldu", "iptal", "arsiv")  # arsiv = removed from the list, kept in the file (23 Eki #31)
CLOSED = ("durduruldu", "iptal", "arsiv")
QUEUE_HEAD = re.compile(r"^## (?P<no>\d+) \u00b7 (?P<ad>.+?) \u00b7 durum: (?P<durum>[^\u00b7]+?)(?P<son> \u00b7 .*)?$")
OPEN_QUEUE = re.compile(r"(bekliyor|ba\u015flad\u0131)")
SOURCE_KINDS = {
    "youtube": "youtube_kanallari",
    "reddit": "reddit",
    "github": "github_aramalari",
    "haber": "haber_aramalari",
}
FEED = "rss"  # extra kind in the product: any RSS/Atom address (also the regional pioneer feeds)


def plain(s: Any) -> str:
    """Comparison text that ignores Turkish letters and case (Cukur = cukur = CUKUR)."""
    s = str(s or "").replace("\u0130", "i").replace("I", "\u0131").lower()
    s = s.translate(str.maketrans("\u00e7\u011f\u0131\u00f6\u015f\u00fc", "cgiosu"))
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def _file() -> str:
    return paths.veri("konular.json")


def load() -> dict[str, Any]:
    v = paths.read_json(_file(), {})
    if not isinstance(v, dict):
        v = {}
    v.setdefault("konular", [])
    v.setdefault("kaynak_durum", {})
    return v


def save(v: dict[str, Any]) -> None:
    paths.write_json(_file(), v)


def log_change(item_id: str, name: str, what: str, old: Any, new: Any, who: str, why: str = "") -> None:
    paths.append_jsonl(
        paths.veri("degisiklikler.jsonl"),
        [
            {
                "zaman": paths.now(),
                "kim": who,
                "liste": "radar",
                "id": item_id,
                "ad": name,
                "ne": what,
                "eski": str(old),
                "yeni": str(new),
                "neden": why,
            }
        ],
    )


def _id(prefix: str, text: str) -> str:
    return prefix + hashlib.sha1(plain(text).encode()).hexdigest()[:8]  # noqa: S324 - an id, not security


def _has_word(key: str, text: str) -> bool:
    a = plain(key).strip()
    return bool(a) and re.search(r"(?<![a-z0-9])" + re.escape(a), text) is not None


def blocked(*texts: Any, v: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """The closed topic a text touches, or None."""
    v = v or load()
    m = plain(" ".join(str(t or "") for t in texts))
    for k in v["konular"]:
        if k.get("durum") in CLOSED and any(_has_word(a, m) for a in k.get("anahtar", [])):
            return dict(k)
    return None


def source_closed(key: str, v: dict[str, Any] | None = None) -> bool:
    v = v or load()
    return (v["kaynak_durum"].get(key) or {}).get("durum") in CLOSED


# ---------------------------------------------------------------- research queue (read-only markdown, imported)
def queue() -> list[dict[str, Any]]:
    try:
        with open(paths.kok("OTOPSI-SIRASI.md"), encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return []
    out = []
    for i, s in enumerate(lines):
        m = QUEUE_HEAD.match(s)
        if m:
            out.append(
                {"satir": i, "no": int(m["no"]), "ad": m["ad"].strip(), "md_durum": m["durum"].strip(), "id": ""}
            )
            out[-1]["id"] = _id("otopsi-", out[-1]["ad"])
    return out


# ---------------------------------------------------------------- sources as rows
def sources_file() -> str:
    return paths.kok("kaynaklar.json")


def source_rows(v: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    v = v or load()
    k = paths.read_json(sources_file(), {})
    rows: list[dict[str, Any]] = []

    def add(group: str, key: str, name: str, found: bool = False, **extra: Any) -> None:
        d = v["kaynak_durum"].get(key) or {}
        rows.append(
            {
                "id": key,
                "grup": group,
                "ad": name,
                "kesif": found,
                "durum": d.get("durum", "aktif"),
                "neden": d.get("neden", ""),
                **extra,
            }
        )

    for y in k.get("youtube_kanallari", []):
        y = y if isinstance(y, dict) else {"id": str(y), "ad": str(y)}  # an imported folder may list bare ids
        add("YouTube", "yt:" + y.get("id", ""), y.get("ad", ""), tur="youtube")
    for r in k.get("reddit", []):
        add("Reddit", "reddit:" + r, "r/" + r, tur="reddit", sinyal=True)
    for g in k.get("github_aramalari", []):
        add("GitHub", "github:" + g, g, tur="github")
    for h in k.get("haber_aramalari", []):
        add("Haber", "haber:" + h["q"], f"{h['q']} ({h.get('geo', '')})", tur="haber")
    for r in (k.get("yz_oncelik") or {}).get("rss", []):
        add("RSS", "rss:" + r.get("ad", ""), r.get("ad", ""), tur="rss", bolge=r.get("bolge", ""))
    for h in (k.get("yz_oncelik") or {}).get("x_hesaplar", []):
        add("X", "x:" + h, "@" + h, tur="x_oturum", sinyal=True)
    kk = k.get("kesif") or {}
    for h in kk.get("haber_aramalari", []):
        add("Kesif", "haber:" + h["q"], f"{h['q']} ({h.get('geo', '')})", True, tur="haber")
    for r in kk.get("reddit", []):
        add("Kesif", "reddit:" + r["q"], "r/" + r["q"], True, tur="reddit", sinyal=True)
    for g in kk.get("github_aramalari", []):
        add("Kesif", "github:" + g["q"], g["q"], True, tur="github")
    return rows


# ---------------------------------------------------------------- changes (desk and command line)
def set_state(target: str, new: str, why: str = "", who: str = "sen \u00b7 Ellipix") -> dict[str, Any]:
    if new not in STATES:
        raise ValueError(paths.msg("e_state"))
    v = load()
    rec = {"tarih": paths.now(), "durum": new, "kim": who, "neden": why}
    if ":" in target and not target.startswith("otopsi-"):  # a radar source
        d = v["kaynak_durum"].setdefault(target, {})
        old = d.get("durum", "aktif")
        d.update(durum=new, neden=why, tarih=rec["tarih"])
        d.setdefault("gecmis", []).append(rec)
        save(v)
        log_change(target, target, "kaynak durumu", old, new, who, why)
        return d
    k = next((x for x in v["konular"] if x["id"] == target), None)
    if k is None and target.startswith("otopsi-"):
        o = next((o for o in queue() if o["id"] == target), None)
        if o is None:
            raise KeyError(target)
        k = {"id": target, "tur": "otopsi", "ad": o["ad"], "anahtar": [], "eklendi": paths.now()}
        v["konular"].append(k)
    if k is None:
        raise KeyError(target)
    old = k.get("durum", "aktif")
    k.update(durum=new, neden=why)
    k.setdefault("gecmis", []).append(rec)
    save(v)
    log_change(target, k["ad"], "konu durumu", old, new, who, why)
    return k


def add_topic(
    name: str, keys: Any = (), state: str = "aktif", why: str = "", who: str = "sen \u00b7 Ellipix"
) -> dict[str, Any]:
    name = str(name or "").strip()[:160]
    if not name:
        raise ValueError(paths.msg("e_name_empty"))
    if state not in STATES:
        raise ValueError(paths.msg("e_state"))
    if isinstance(keys, str):
        keys = keys.split(",")
    v = load()
    kid = _id("konu-", name)
    if any(x["id"] == kid for x in v["konular"]):
        raise ValueError(paths.msg("e_topic_exists"))
    words = [a.strip() for a in keys if a and a.strip()][:12] or [name]
    k = {
        "id": kid,
        "tur": "konu",
        "ad": name,
        "anahtar": words,
        "durum": state,
        "neden": why,
        "eklendi": paths.now(),
        "gecmis": [{"tarih": paths.now(), "durum": state, "kim": who, "neden": why or "eklendi"}],
    }
    v["konular"].append(k)
    save(v)
    log_change(kid, name, "konu eklendi", "", state, who, why)
    return k


def edit_topic(kid: str, keys: Any, who: str = "sen \u00b7 Ellipix") -> dict[str, Any]:
    if isinstance(keys, str):
        keys = keys.split(",")
    v = load()
    k = next((x for x in v["konular"] if x["id"] == kid), None)
    if not k:
        raise KeyError(kid)
    new = [a.strip() for a in keys if a and a.strip()][:12] or [k["ad"]]
    log_change(kid, k["ad"], "anahtar kelimeler", ", ".join(k.get("anahtar", [])), ", ".join(new), who)
    k["anahtar"] = new
    k.setdefault("gecmis", []).append(
        {"tarih": paths.now(), "durum": k.get("durum"), "kim": who, "neden": "duzenlendi"}
    )
    save(v)
    return k


def add_source(kind: str, value: str, name: str = "", region: str = "", who: str = "sen \u00b7 Ellipix") -> str:
    """Add a source to <kok>/kaynaklar.json; the next scan reads it. Returns the source key."""
    if kind not in (*SOURCE_KINDS, FEED):
        raise ValueError(paths.msg("e_kind"))
    value = str(value or "").strip()
    if not value:
        raise ValueError(paths.msg("e_value_empty"))
    k = paths.read_json(sources_file(), {})
    if kind == FEED:
        if not re.match(r"https?://[^\s/]+\.[^\s/]+", value):
            raise ValueError(paths.msg("e_rss_url"))
        lst = k.setdefault("yz_oncelik", {}).setdefault("rss", [])
        if any(x.get("url") == value for x in lst):
            raise ValueError(paths.msg("e_exists"))
        name = (name or re.sub(r"^https?://(www\.)?", "", value).split("/")[0])[:80]
        lst.append({"ad": name, "url": value, **({"bolge": region[:2].upper()} if region else {})})
        key = "rss:" + name
    else:
        lst = k.setdefault(SOURCE_KINDS[kind], [])
        if kind == "youtube":
            m = re.search(r"(UC[\w-]{20,})", value)
            if not m:
                raise ValueError(paths.msg("e_yt_id"))
            if any(x.get("id") == m[1] for x in lst):
                raise ValueError(paths.msg("e_exists"))
            lst.append({"ad": name or m[1], "id": m[1]})
            key = "yt:" + m[1]
        elif kind == "reddit":
            d = re.sub(r"^.*?/r/|^r/", "", value).strip("/ ")
            if not re.fullmatch(r"[A-Za-z0-9_]{3,21}", d):
                raise ValueError(paths.msg("e_subreddit"))
            if d.lower() in {x.lower() for x in lst}:
                raise ValueError(paths.msg("e_exists"))
            lst.append(d)
            key = "reddit:" + d
        elif kind == "github":
            if value.lower() in {x.lower() for x in lst}:
                raise ValueError(paths.msg("e_exists"))
            lst.append(value[:80])
            key = "github:" + value[:80]
        else:
            if any(x["q"].lower() == value.lower() for x in lst):
                raise ValueError(paths.msg("e_exists"))
            lst.append({"q": value[:80], "geo": (region or "US")[:2].upper(), "dil": "en"})
            key = "haber:" + value[:80]
    paths.write_json(sources_file(), k)
    v = load()
    d = v["kaynak_durum"].setdefault(key, {})
    d["durum"] = "aktif"
    d.setdefault("gecmis", []).append({"tarih": paths.now(), "durum": "aktif", "kim": who, "neden": "eklendi"})
    save(v)
    log_change(key, name or value, "kaynak eklendi", "", kind, who)
    return key


def last_scan() -> dict[str, Any]:
    folder = paths.rapor()
    try:
        names = sorted(n for n in os.listdir(folder) if re.fullmatch(r"\d{4}-\d{2}-\d{2}(-elle-\d{4})?\.md", n))
    except OSError:
        return {}
    if not names:
        return {}
    name = names[-1]
    with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as f:
        t = f.read()

    def num(pat: str) -> str:
        m = re.search(pat, t)
        return m.group(1) if m else ""

    return {
        "tarih": name[:10],
        "rapor": name,
        "toplanan": num(r"Toplanan: ([\d.]+)"),
        "puanlanan": num(r"Puanlanan: ([\d.]+)"),
        "yeni": num(r"Yeni bulgu: ([\d.]+)"),
        "iyi": len(re.findall(r"^- \*\*\[\d+", t, re.M)),
        "guclu": len(re.findall(r"^- \*\*\[(?:9|10)\b", t, re.M)),
        "kart": 0,
        "kapi": num(r"G\u00fcvenlik kap\u0131s\u0131: ([^\n]+)")[:120],
    }


def summary() -> dict[str, Any]:
    """The desk's one view: topics + research queue + radar sources, each with its state."""
    v = load()
    state = {k["id"]: k for k in v["konular"]}
    q = []
    for o in queue():
        k = state.get(o["id"], {})
        d = k.get("durum") or ("iptal" if o["md_durum"].startswith("iptal") else "aktif")
        hit = blocked(o["ad"], v=v)
        q.append(
            {
                **{x: o[x] for x in ("id", "no", "ad", "md_durum")},
                "durum": d,
                "engelleyen": hit["ad"] if hit and d == "aktif" and OPEN_QUEUE.match(o["md_durum"]) else "",
                "neden": k.get("neden", ""),
            }
        )
    open_q = [x for x in q if x["durum"] == "aktif" and OPEN_QUEUE.match(x["md_durum"]) and not x["engelleyen"]]
    return {
        "son_tarama": last_scan(),
        "konular": [k for k in v["konular"] if k.get("tur") != "otopsi" and k.get("durum") != "arsiv"],
        "otopsi": [x for x in q if x["durum"] != "arsiv"],
        "kaynaklar": [r for r in source_rows(v) if r.get("durum") != "arsiv"],
        "acik_otopsi": len(open_q),
    }


if __name__ == "__main__":
    print(json.dumps(summary(), ensure_ascii=False, indent=1)[:4000])
