"""Access network measurement: the old path (paths.fetch + collect.clean) against the real "research this now" path
(quick.add + quick.run, which reads links through the access router), same 30 public URLs.

    RADAR_KOK=<tmp>/radar RADAR_ARAC_PY=<tools python> python -I erisim_olcum.py <out.json> [--oturum-kopyasi] [--toplu]

--toplu pastes the 30 links the way a person would (3 per line, 5 lines per job, two jobs one after the other) and
times the whole thing; without it every link is its own job, one after another (the 25 Oct baseline).

--oturum-kopyasi switches the session copy on for the run and back to what it was afterwards; it refuses to run
outside a temporary data folder.

"read" means the same for both: at least erisim.NEED characters of text (a binary PDF/Word body decoded as text
does not count for the old path). "okunur" is the readable part of the old text (trafilatura on the same body).
Time is wall-clock seconds of the real run, tool start-up included.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import collect  # noqa: E402
import erisim  # noqa: E402
import paths  # noqa: E402
import quick  # noqa: E402

URLS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "erisim_urls.json"), encoding="utf-8"))


def old(url: str) -> dict:
    t0 = time.time()
    try:
        body = paths.fetch(url, timeout=30)
        binary = body[:4] in (b"%PDF", b"PK\x03\x04")
        text = "" if binary else collect.clean(body.decode("utf-8", "replace"), n=10**9)
        res = {"metin": len(text), "hata": "binary body, no reader" if binary else "", "sn": round(time.time() - t0, 1)}
        # how much of that is readable text (the old cleaner keeps script and style): same extractor as the router
        res["okunur"] = (
            0 if binary else len(erisim.Router(sleep=lambda s: None).text_of_html(body.decode("utf-8", "replace")))
        )
    except Exception as e:  # noqa: BLE001 - a measurement row, not a crash
        res = {"metin": 0, "okunur": 0, "hata": f"{type(e).__name__}: {str(e)[:60]}", "sn": round(time.time() - t0, 1)}
    need = erisim.NEED.get(erisim.platform(url), erisim.NEED["*"])
    return {**res, "okundu": res["metin"] >= need}  # time is the fetch alone, not our extra extraction


def new(url: str) -> dict:
    t0 = time.time()
    rec = quick.add(url)
    quick.run(rec["id"], paths.fetch, pause=True)
    done = next(r for r in paths.read_json(paths.veri("hizli_tarama.json"), []) if r["id"] == rec["id"])
    s = (done.get("sonuclar") or [{}])[0]
    need = erisim.NEED.get(erisim.platform(url), erisim.NEED["*"])
    time.sleep(1.1)  # quick job ids are per second
    return {
        "okundu": int(s.get("okunan") or 0) >= need,
        "metin": int(s.get("okunan") or 0),
        "yol": s.get("yol"),
        "kuyruk": bool(s.get("kuyruk")) or ("engel" in s and "kendi" in str(s.get("engel", "")).lower()),
        "engel": str(s.get("engel", ""))[:120],
        "erisim": str(s.get("erisim", ""))[:300],
        "sn": round(time.time() - t0, 1),
    }


def batch(items: list[dict]) -> tuple[dict[str, dict], float]:
    t0 = time.time()
    got: dict[str, dict] = {}
    seen: dict[str, float] = {}  # seconds from the start until the page first showed on the card
    real = quick._update

    def spy(rid: str, **kw: object) -> None:
        for s in kw.get("sonuclar") or []:  # type: ignore[union-attr]
            if s.get("okunan") or s.get("engel"):
                seen.setdefault(s.get("oge", ""), round(time.time() - t0, 1))
        real(rid, **kw)

    quick._update = spy  # measurement only: watch the card the way the screen does
    urls = [i["url"] for i in items]
    for k in range(0, len(urls), 15):
        part = urls[k : k + 15]
        rec = quick.add(chr(10).join(" ".join(part[j : j + 3]) for j in range(0, len(part), 3)))
        quick.run(rec["id"], paths.fetch, pause=True)
        done = next(r for r in paths.read_json(paths.veri("hizli_tarama.json"), []) if r["id"] == rec["id"])
        for s in done.get("sonuclar") or []:
            got[s.get("oge", "")] = s
        time.sleep(1.1)  # quick job ids are per second
    rows = {}
    for u in urls:
        s = got.get(u, {})
        need = erisim.NEED.get(erisim.platform(u), erisim.NEED["*"])
        rows[u] = {
            "okundu": int(s.get("okunan") or 0) >= need,
            "metin": int(s.get("okunan") or 0),
            "yol": s.get("yol"),
            "kuyruk": bool(s.get("kuyruk")) or ("engel" in s and "kendi" in str(s.get("engel", "")).lower()),
            "engel": str(s.get("engel", ""))[:120],
            "erisim": str(s.get("erisim", ""))[:300],
            "kartta_sn": seen.get(u),
        }
    quick._update = real
    return rows, round(time.time() - t0, 1)


def main() -> None:
    out_file = sys.argv[1]
    before = erisim.settings()["oturum_kopyasi"]
    if "--oturum-kopyasi" in sys.argv:
        if not paths.root().startswith(os.path.realpath(tempfile.gettempdir())):
            raise SystemExit("--oturum-kopyasi only in a temporary data folder, never the person's real one")
        erisim.set_settings({"oturum_kopyasi": True})
    rows = []
    try:
        if "--toplu" in sys.argv:
            got, secs = batch(URLS)
            rows = [{**item, "yeni": got[item["url"]]} for item in URLS]
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump({"toplu_sn": secs, "satirlar": rows}, f, ensure_ascii=False, indent=1)
            print("toplu", secs, "s", sum(r["yeni"]["okundu"] for r in rows), "read", flush=True)
            return
        for item in URLS:
            row = {**item, "eski": old(item["url"]), "yeni": new(item["url"])}
            rows.append(row)
            print(item["tur"], item["url"], "old", row["eski"]["okundu"], "new", row["yeni"]["okundu"], flush=True)
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(rows, f, ensure_ascii=False, indent=1)
    finally:
        erisim.set_settings({"oturum_kopyasi": before})  # never leave the switch where the person did not put it


if __name__ == "__main__":
    main()
