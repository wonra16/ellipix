"""Clean start and bring-back, item by item (Tur 22 fix 8, owner 27 Eki; the bring-in-earlier-work rules).

The person's old world (an earlier app's projects, threads, internal records) must not leak into a new start. So:

* ``durum(data)``: read only. What is here now, whether the person has chosen, and the dated clean-start backups.
* ``temizle(data)``: "Start clean". The work in the data folder MOVES into ``yedekler/temiz-<date>/`` inside the
  same data folder (never deleted): each work list is copied there and then emptied through the store (versioned),
  change logs are copied and emptied, project files and reports are moved. Settings, agents and connections stay
  (the WORKSPACE rows of yerel/yalniz_burada plus the person's own setup lists).
* ``liste(...)``: the checklist (title, last date, size) of the projects in a backup, or in the data folder now.
* ``geri_getir(data, yedek, ids | hepsi)``: copies chosen projects back, with every row about them (cards, plans,
  messages, notes, then what is about those cards) and their project folder. The backup stays whole.
* ``sec(data, secim, ids)``: the first-run / Settings choice: "hepsi" keeps all, "temiz" and "sec" start clean;
  "sec" then brings back only the ticked projects. Nothing moves before the person's yes (the POST).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import time
from typing import Any

from store import FileStore

KAYIT = "baslangic"  # the person's choice: {secim, tarih, yedek, geri: [ids]}
# never moved: the person's setup, agents and connections (yerel/yalniz_burada.WORKSPACE) and this record
KALIR = frozenset(
    {"ajanlar", "baglantilar", "ayarlar", "ayarlar_v2", "kim_yapar", "yonlendirme", "tekrar_masa", "butce",
     "yurutucu_kota", "tarifler", "kabul_metinleri", "rehber_gonderim", "drive", "tekrar_anahtarlari",
     "harcama", "kurallar", "rutinler", "takvim_google", "getirilenler", "dis_baglantilar", KAYIT}
)  # fmt: skip
KOKLER = ("projeler", "raporlar", "bilgi", "belgeler", "paylasim", "ses", "zanaat", "kucuk", "radar")
GEVSEK = ("aktarma.json",)  # the last import's record: part of the old world
GELEN = "p-gelen"
TARIH = re.compile(r"\d{4}-\d{2}-\d{2}")
TARIH_ALAN = ("tarih", "guncel", "guncelleme", "son_tarih", "olusturma", "zaman", "sonuc_tarih", "updated_at",
              "created_at")  # fmt: skip
YEDEK_ON = "temiz-"


def _veri(data: str) -> str:
    return os.path.join(data, "veri")


def _yedek_kok(data: str) -> str:
    return os.path.join(data, "yedekler")


def _adlar(veri: str) -> list[str]:
    if not os.path.isdir(veri):
        return []
    return sorted(f[:-5] for f in os.listdir(veri) if re.fullmatch(r"[a-z0-9_]+\.json", f))


def _json(path: str, bos: Any) -> Any:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return bos


def _yaz(path: str, data: Any) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def _satirlar(data: Any) -> list[Any]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [r for v in data.values() if isinstance(v, list) for r in v]
    return []


def _projeler(data: Any) -> list[dict[str, Any]]:
    rows = data.get("projeler", []) if isinstance(data, dict) else data
    return [p for p in rows or [] if isinstance(p, dict) and p.get("id")]


def _gelen_mi(p: dict[str, Any]) -> bool:
    return bool(p.get("gelen")) or p.get("id") == GELEN


def _bos(data: Any, ad: str) -> Any:
    """The empty form of a list: a list stays a list; {"projeler": [...]} keeps only the Inbox row."""
    if ad == "projeler":
        gelen = [p for p in _projeler(data) if _gelen_mi(p)]
        return {**data, "projeler": gelen} if isinstance(data, dict) else gelen
    return {} if isinstance(data, dict) else []


def _boyut(path: str) -> int:
    if not os.path.isdir(path):
        return 0
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, names in os.walk(path) for f in names)


def _klasor_anahtari(pid: str) -> str:
    return re.sub(r"[^a-z0-9-]", "", re.sub(r"^p-", "", str(pid)))  # medya.folder_key, the one rule


def _hakkinda(row: Any, sahip: set[str], ids: set[str]) -> bool:
    from yerel.yalniz_burada import about  # noqa: PLC0415 - the one "is this row about that project" rule

    return about(row, sahip, ids)


def _sahipler(koleksiyonlar: dict[str, Any], ids: set[str]) -> set[str]:
    """The projects' ids plus the own ids of every row about them; twice, so a row about a card follows the card."""
    sahip = set(ids)
    for _ in range(2):
        for ad, data in koleksiyonlar.items():
            if ad == "projeler":
                continue
            for r in _satirlar(data):
                if isinstance(r, dict) and _hakkinda(r, sahip, ids):
                    sahip |= {str(r[k]) for k in ("id", "card_id") if isinstance(r.get(k), str) and r[k]}
    return sahip


def _koleksiyonlar(veri: str) -> dict[str, Any]:
    return {ad: _json(os.path.join(veri, ad + ".json"), None) for ad in _adlar(veri) if ad not in KALIR}


def liste(veri: str, kok: str) -> list[dict[str, Any]]:
    """The checklist: every project (not the Inbox) with its title, last date and size (rows about it + file bytes)."""
    kol = _koleksiyonlar(veri)
    out = []
    for p in _projeler(kol.get("projeler")):
        if _gelen_mi(p):
            continue
        pid = str(p["id"])
        sahip = _sahipler(kol, {pid})
        satir = [
            r
            for ad, d in kol.items()
            if ad != "projeler"
            for r in _satirlar(d)
            if isinstance(r, dict) and _hakkinda(r, sahip, {pid})
        ]
        tarihler = [
            str(r[k])[:10] for r in [p, *satir] for k in TARIH_ALAN if isinstance(r.get(k), str) and TARIH.match(r[k])
        ]
        out.append(
            {
                "id": pid,
                "ad": str(p.get("ad") or p.get("baslik") or pid),
                "tarih": max(tarihler) if tarihler else "",
                "kayit": len(satir),
                "bayt": _boyut(os.path.join(kok, "projeler", _klasor_anahtari(pid))),
            }
        )
    return sorted(out, key=lambda x: x["tarih"], reverse=True)


def yedekler(data: str) -> list[dict[str, Any]]:
    kok = _yedek_kok(data)
    if not os.path.isdir(kok):
        return []
    adlar = sorted(
        (n for n in os.listdir(kok) if n.startswith(YEDEK_ON) and os.path.isdir(os.path.join(kok, n))), reverse=True
    )
    return [{"id": n, "tarih": _json(os.path.join(kok, n, "TEMIZ.json"), {}).get("tarih", "")} for n in adlar]


def durum(data: str) -> dict[str, Any]:
    kayit = _json(os.path.join(_veri(data), KAYIT + ".json"), {}) or {}
    simdi = liste(_veri(data), data)
    return {"secim": kayit.get("secim"), "kayit": kayit, "projeler": simdi,
            # ask once: work is here (an earlier app's, a move_home copy) and the person has not chosen yet
            "sor": not kayit.get("secim") and bool(simdi), "yedekler": yedekler(data)}  # fmt: skip


def _yedek_yolu(data: str, yedek: str) -> str:
    if not re.fullmatch(YEDEK_ON + r"[0-9-]+", yedek or ""):
        raise ValueError("yedek")
    path = os.path.join(_yedek_kok(data), yedek)
    if not os.path.isdir(path):
        raise ValueError("yedek")
    return path


def temizle(data: str) -> dict[str, Any]:
    """Start clean: the work moves into yedekler/temiz-<date>/ (copy, then empty through the store; folders move)."""
    veri, stamp = _veri(data), time.strftime("%Y%m%d-%H%M%S")
    hedef, n = os.path.join(_yedek_kok(data), YEDEK_ON + stamp), 1
    while os.path.exists(hedef):
        n += 1
        hedef = os.path.join(_yedek_kok(data), f"{YEDEK_ON}{stamp}-{n}")
    os.makedirs(os.path.join(hedef, "veri"))
    store = FileStore(veri)
    tasinan: list[str] = []
    for ad in _adlar(veri):
        if ad in KALIR:
            continue
        shutil.copy2(os.path.join(veri, ad + ".json"), os.path.join(hedef, "veri", ad + ".json"))  # the backup first
        body, surum = store.oku(ad)
        store.yaz(ad, _bos(body, ad), surum)  # versioned: an open page holding the old list gets 409, not old data
        tasinan.append(ad)
    for f in sorted(os.listdir(veri)):
        if f.endswith(".jsonl"):  # change logs: the internal records that leaked (finding 2) go with the backup
            shutil.copy2(os.path.join(veri, f), os.path.join(hedef, "veri", f))
            open(os.path.join(veri, f), "wb").close()
    if os.path.isdir(os.path.join(veri, ".gecmis")):
        shutil.move(os.path.join(veri, ".gecmis"), os.path.join(hedef, "veri", ".gecmis"))
    klasorler = []
    for k in [*KOKLER, *GEVSEK]:
        src = os.path.join(data, k)
        if os.path.exists(src):
            shutil.move(src, os.path.join(hedef, k))
            klasorler.append(k)
            if k in KOKLER:
                os.makedirs(src)
    profil = os.path.join(hedef, "radar", "profil.json")  # the person's Radar setup stays; its findings move
    if os.path.isfile(profil):
        shutil.copy2(profil, os.path.join(data, "radar", "profil.json"))
    projeler = liste(os.path.join(hedef, "veri"), hedef)
    _yaz(os.path.join(hedef, "TEMIZ.json"), {"tarih": time.strftime("%Y-%m-%dT%H:%M:%S"), "koleksiyonlar": tasinan,
                                             "klasorler": klasorler, "projeler": projeler})  # fmt: skip
    return {"yedek": os.path.basename(hedef), "projeler": projeler, "koleksiyon": len(tasinan)}


def _birlestir(simdi: Any, gelen: list[Any], ad: str) -> Any:
    """Rows come back next to what is here now; a row whose id is already here is not doubled."""
    var = {str(r.get("id")) for r in _satirlar(simdi) if isinstance(r, dict) and r.get("id")}
    yeni = [r for r in gelen if not (isinstance(r, dict) and r.get("id") and str(r["id"]) in var)]
    if isinstance(simdi, dict):
        anahtar = "projeler" if ad == "projeler" else next((k for k, v in simdi.items() if isinstance(v, list)), None)
        if anahtar is None:
            return simdi
        return {**simdi, anahtar: [*simdi.get(anahtar, []), *yeni]}
    return [*(simdi or []), *yeni]


def _dosya_kopyala(src: str, dst: str) -> int:
    """Copy what is missing (never overwrite what is here now)."""
    n = 0
    for d, _, names in os.walk(src):
        for f in names:
            hedef = os.path.join(dst, os.path.relpath(os.path.join(d, f), src))
            if not os.path.exists(hedef):
                os.makedirs(os.path.dirname(hedef), exist_ok=True)
                shutil.copy2(os.path.join(d, f), hedef)
                n += 1
    return n


def geri_getir(data: str, yedek: str, ids: list[str] | None = None, hepsi: bool = False) -> dict[str, Any]:
    """Bring chosen projects (or everything) back from a clean-start backup. The backup stays as it is."""
    kok = _yedek_yolu(data, yedek)
    kol = _koleksiyonlar(os.path.join(kok, "veri"))
    tum = {str(p["id"]) for p in _projeler(kol.get("projeler")) if not _gelen_mi(p)}
    secili = tum if hepsi else {str(i) for i in ids or [] if str(i) in tum}
    if not secili and not hepsi:
        raise ValueError("projeler")
    sahip = _sahipler(kol, secili)
    store = FileStore(_veri(data))
    satir = 0
    for ad, body in kol.items():
        if body is None:
            continue
        if ad == "projeler":
            gelen = [p for p in _projeler(body) if str(p["id"]) in secili]
        elif hepsi:
            gelen = _satirlar(body)
        else:
            gelen = [r for r in _satirlar(body) if isinstance(r, dict) and _hakkinda(r, sahip, secili)]
        simdi, surum = store.oku(ad)
        if hepsi and isinstance(body, dict) and not any(isinstance(v, list) for v in body.values()) and not simdi:
            store.yaz(ad, body, surum)  # a plain object (status, counters) comes back whole when nothing replaced it
            continue
        if gelen:
            store.yaz(ad, _birlestir(simdi if simdi is not None else _bos(body, ad), gelen, ad), surum)
            satir += len(gelen)
    dosya = 0
    for pid in sorted(secili):
        anahtar = _klasor_anahtari(pid)
        if anahtar and os.path.isdir(os.path.join(kok, "projeler", anahtar)):
            dosya += _dosya_kopyala(os.path.join(kok, "projeler", anahtar), os.path.join(data, "projeler", anahtar))
    if hepsi:
        for k in KOKLER:
            if k != "projeler" and os.path.isdir(os.path.join(kok, k)):
                dosya += _dosya_kopyala(os.path.join(kok, k), os.path.join(data, k))
    kayit, surum = store.oku(KAYIT)
    kayit = dict(kayit or {})
    kayit["geri"] = sorted({*kayit.get("geri", []), *secili})
    store.yaz(KAYIT, kayit, surum)
    return {"yedek": yedek, "projeler": sorted(secili), "kayit": satir, "dosya": dosya}


def sec(data: str, secim: str, ids: list[str] | None = None) -> dict[str, Any]:
    """The person's choice (first run or Settings). "hepsi": nothing moves; "temiz": start clean; "sec": start clean,
    then only the ticked projects come back."""
    if secim not in ("hepsi", "temiz", "sec"):
        raise ValueError("secim")
    if secim == "sec" and not ids:
        raise ValueError("projeler")
    out: dict[str, Any] = {"secim": secim}
    if secim != "hepsi":
        out.update(temizle(data))
        if secim == "sec":
            out["geri"] = geri_getir(data, out["yedek"], ids)
    store = FileStore(_veri(data))
    kayit, surum = store.oku(KAYIT)
    kayit = {**(kayit or {}), "secim": secim, "tarih": time.strftime("%Y-%m-%dT%H:%M:%S"), "yedek": out.get("yedek")}
    store.yaz(KAYIT, kayit, surum)
    return out
