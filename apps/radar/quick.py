"""Quick scan / "research this now": only what the person left (a topic, a link), nothing else.

    RADAR_KOK=<data>/radar python -I quick.py <id>

A topic is searched across the open sources (HN, GitHub, news TR + US, Hugging Face), scored on the same scale and
traced to its first source. A link is read once through the safety gate and traced; X and other social posts are
not fetched (they are read only in the person's own browser session). Record: <veri>/hizli_tarama.json.
"""

from __future__ import annotations

import json
import os
import re
import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Any

if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import brain  # noqa: E402
import collect  # noqa: E402
import erisim  # noqa: E402
import gate  # noqa: E402
import iz  # noqa: E402
import paths  # noqa: E402
import provenance  # noqa: E402
import scale  # noqa: E402
import scan  # noqa: E402
import session  # noqa: E402
import teslim  # noqa: E402
import topics  # noqa: E402
import yardim  # noqa: E402

# never fetched by the machine; Instagram and TikTok now go through the access router (their official embed and
# oEmbed first, a single public post only), X stays the person's own session (README rule)
LINK_POOL = 18  # every link of a job at once (6 lines x 3 links, #420); the tools set their own concurrency
SOCIAL = ("x.com", "twitter.com", "threads.net", "facebook.com", "linkedin.com")


def _file() -> str:
    return paths.veri("hizli_tarama.json")


AMAC = ("karar", "icerik", "ogrenme", "satin_alma", "teslim")  # goal card field 1 (RADAR-UCTAN-UCA 1.1)


def goal(raw: Any) -> dict[str, str]:
    """The goal card's 3 fields, cleaned: what for, by when / in what form, what you already know."""
    g = raw if isinstance(raw, dict) else {}
    out = {
        "amac": str(g.get("amac") or "") if g.get("amac") in AMAC else "",
        "zaman_bicim": str(g.get("zaman_bicim") or "").strip()[:200],
        "bildigin": str(g.get("bildigin") or "").strip()[:1000],
        "ulke": str(g.get("ulke") or "").upper() if re.fullmatch(r"[A-Za-z]{2}", str(g.get("ulke") or "")) else "",
        "meslek": " ".join(str(g.get("meslek") or "").split())[:60],  # any field the person names is kept (#390)
    }
    return {k: v for k, v in out.items() if v}


AS_WRITTEN = "aynen"  # #402 "Search as I wrote it": the words exactly as typed, neutral recipe, no guess, no rewrite


def remember(hedef: dict[str, str]) -> None:
    """The browser's region becomes the profile's country once (the night scan reads it too); a profession the
    person picked is kept. Nothing else of the goal card is stored in the profile."""
    p = paths.kok("profil.json")
    prof = paths.read_json(p, {})
    new: dict[str, str] = {}
    if hedef.get("ulke") and not prof.get("ulke"):
        new["ulke"] = hedef["ulke"]
    if hedef.get("meslek") and hedef["meslek"] != prof.get("meslek"):
        new["meslek"] = hedef["meslek"]
    if new:
        paths.write_json(p, {**prof, **new})


def add(text: str, images: int = 0, niyet: str = "", hedef: Any = None, yalniz: Any = None) -> dict[str, Any]:
    """yalniz = "only these sources" (#126): kinds and/or sites the person picked; nothing else is searched."""
    text = str(text or "").strip()[:4000]
    if not text:
        raise ValueError(paths.msg("e_empty_quick"))
    kinds, sites = collect.only_these(yalniz)  # ValueError on a pick that is neither a source nor a site
    rows = paths.read_json(_file(), [])
    picked = niyet if re.fullmatch(r"N\d{1,2}", str(niyet)) or niyet in (AS_WRITTEN, yardim.IZ) else ""
    g = goal(hedef)
    remember(g)
    rec = {
        "id": "h-" + time.strftime("%Y%m%d%H%M%S"),
        "tarih": paths.now(),
        "metin": text,
        "ekler": [],
        "durum": "sirada",
        "resim_sayisi": images,
        "niyet": picked,  # "" = guessed from the words, per line
        "niyet_kaynak": picked if picked in (AS_WRITTEN, yardim.IZ) else "secim" if picked else "tahmin",
        "hedef": g,
        "sonuclar": [],
        **({"yalniz": kinds + sites} if kinds or sites else {}),
    }
    rows.append(rec)
    paths.write_json(_file(), rows[-300:])
    return rec


_RECORDS = threading.Lock()  # the pool's threads and the run's own thread update one record file


def _update(rid: str, **fields: Any) -> None:
    with _RECORDS:
        rows = paths.read_json(_file(), [])
        for r in rows:
            if r.get("id") == rid:
                r.update(fields)
        paths.write_json(_file(), rows)


def _summary(
    words: str,
    res: dict[str, Any],
    log: collect.Log,
    niyet: str,
    hedef: dict[str, Any],
    lang: str,
    genis: dict[str, Any],
    queries: list[str],
    done: bool = True,
    taz: str = "",
    yer: str = "",
) -> dict[str, Any]:
    cards = [c for c in res["kartlar"] if not c.get("elendi")]
    # relevance filter: a card matching none of the asked words does not reach the person (kept only if nothing else)
    related = [c for c in cards if (c.get("olcut") or {}).get("alaka", 0) > 2]
    cards = related or cards
    failed = list(dict.fromkeys(log.gaps + log.errors + log.retry))  # sources that did not answer
    gaps = (failed + res.get("gaps", []))[:10]
    t = teslim.build(cards, niyet, hedef, failed, lang, done, read=log.ok, own_session=log.gaps, yer=yer)
    base = {"oge": words, "baslik": words, "niyet": niyet, "tazelik": taz, "bitti": done, **t}
    if not cards:
        return {
            **base,
            "karar": paths.msg("q_karar_gec", lang),
            "ne_bu": paths.msg("r_none", lang),
            "kanit": "; ".join(gaps)[:400],
            "kaynaklar": [],
        }
    top = cards[0]
    decision = "q_karar_dene" if top["puan"] >= 7 else "q_karar_izle" if top["puan"] >= 5 else "q_karar_gec"
    lines = []
    for c in cards[:3]:
        tr = c.get("ilk_kaynak") or {}
        first = ""
        if tr.get("ilk_gorulme"):
            src = tr.get("birincil") or c["url"]
            first = " \u00b7 " + paths.msg(
                "r_first", lang, url=src, tarih=tr["ilk_gorulme"], yollar=", ".join(tr["yollar"])
            )
            first = first.replace("  - ", "")
        lines.append(f"[{c['puan']}] {c['baslik'][:90]}{first}")
    return {
        **base,
        "karar": paths.msg(decision, lang),
        "ne_bu": paths.msg("q_ne", lang, n=len(cards), puan=top["puan"], lo=top["aralik"][0], hi=top["aralik"][1]),
        "kanit": " | ".join(lines),
        "guven": "; ".join(top.get("kanit_satiri", [])),
        "kaynaklar": [c["url"] for c in cards[:4]],
        "anlasilan": genis.get("anlasilan", ""),
        "sorgular": queries,
        "kartlar": [scan._slim(c) for c in cards[:10]],
        "bakilamadi": gaps,
    }


def plan(
    words: str, prof: dict[str, Any], niyet: str = "", hedef: dict[str, Any] | None = None, yalniz: Any = None
) -> dict[str, Any]:
    """What a quick scan of these words will do, without the network: intent, window, sources, country, the
    profession's primary sites and version queries. The scan and the offline measurement (olcum.py) share it."""
    hedef = hedef or {}
    r = paths.rules()
    aynen = niyet == AS_WRITTEN or bool(collect.OPERATOR.search(words))
    picked = bool(niyet) and niyet != AS_WRITTEN
    if niyet == AS_WRITTEN:
        niyet = ""
    elif not niyet:  # the person's choice wins; else the guess only when sure enough to be shown (R1), else neutral
        u = scale.understand(words, context=scale.context_intents(prof, hedef))
        field = ((r.get("meslek_kaynak") or {}).get(scale.profession(prof, hedef, r)) or {}).get("niyet") or []
        niyet = scale.shown(u, field, r)  # an unsure guess counts only where the field measurably gains
    rec = scale.recipe(niyet, r)
    taz = scale.freshness(niyet, words, picked=picked)
    yer = hedef.get("ulke") or collect.country(prof)  # the browser's region, else the profile
    meslek = scale.profession(prof, hedef, r)
    want = scale.version(words) if rec.get("surum_esle") else {}
    kinds = list(rec.get("kaynaklar") or r.get("hizli_kaynak") or [])
    if not prof.get("reddit_acik", True):
        kinds = [k for k in kinds if k != "reddit"]
    sites = [] if aynen else collect.profession_sites(meslek, yer, niyet)  # as written: nothing added (#402)
    lens = (r.get("meslek_kaynak") or {}).get(meslek) or {}
    if not niyet and not aynen and lens.get("resmi") and "resmi" not in kinds:  # law, trade: texts in force too
        kinds = [*kinds, "resmi"]
    if sites and "meslek" not in kinds:  # a known intent reads its field first; a neutral one only adds it last
        kinds = ["meslek", *kinds] if niyet else [*kinds, "meslek"]
    own_kinds, own_sites = collect.only_these(yalniz)
    if own_kinds or own_sites:  # #126 "only these sources": the person's pick replaces the recipe, nothing is added
        kinds, sites = [*own_kinds, *(["siteler"] if own_sites else [])], []
    return {
        "yalniz": own_kinds + own_sites,
        "yalniz_siteler": own_sites,
        "niyet": niyet,
        "tazelik": taz,
        "yer": yer,
        "meslek": meslek,
        "meslek_siteleri": sites,
        "kaynaklar": kinds,
        "meslek_bilinmiyor": bool(meslek) and meslek not in (r.get("meslek_kaynak") or {}),  # neutral path
        "surum": want,
        "ek_sorgu": [f'"{want["arac"]} {want["surum"]}"'] if want else [],
        "aynen": aynen,
    }


def topic_result(
    words: str,
    prof: dict[str, Any],
    fetch: collect.Fetch,
    pause: bool,
    niyet: str = "",
    hedef: dict[str, Any] | None = None,
    partial: Callable[[dict[str, Any]], None] | None = None,
    yalniz: Any = None,
) -> dict[str, Any]:
    """One topic line. With `partial`, an LLM-free first pass (the person's own words, rule scores, no source
    tracing) is handed over source by source, as each answers; then the full pass (query expansion, first sources)
    replaces it. The sources and their time window come from the intent recipe, the same freshness the screen
    shows (scale.freshness): a timeless or standing-text intent is not cut to the last months (#388)."""
    lang = prof.get("dil", "tr")
    hedef = hedef or {}
    p = plan(words, prof, niyet, hedef, yalniz)
    own = p["yalniz_siteler"]
    niyet, taz, yer, kinds, meslek, want = p["niyet"], p["tazelik"], p["yer"], p["kaynaklar"], p["meslek"], p["surum"]
    log = collect.Log(fetch, pause)
    finds: list[dict[str, Any]] = []
    seen: set[str] = set()

    def keep(got: list[dict[str, Any]]) -> int:
        n = 0
        for f in got:
            if f["baslik"] and f["url"] not in seen and not scale.other_version(f["baslik"], want):
                seen.add(f["url"])
                finds.append(f)
                n += 1
        return n

    asked = [collect.plain(words)] + [w for w in collect.plain(words).split() if len(w) > 3]
    if partial is not None:
        quick_prof = {**prof, "beyin_modu": "kural"}
        for _name, job in collect.topic_sources(words, log, kinds, taz, yer, niyet, meslek, own):
            if keep(job()):  # each source's answer reaches the screen at once, not after the slowest one
                first = scan.analyze([dict(f) for f in finds], quick_prof, topics.load(), fetch, 0, False, asked, niyet)
                partial(_summary(words, first, log, niyet, hedef, lang, {}, [words], done=False, taz=taz, yer=yer))
    # #325 intent layer: with the person's local model the words become 3-4 queries (English + the country's language
    # + the broader category); without it the words themselves, as before. Each query is searched, repeats merge.
    # As written, or with the person's own operators: never rewritten (#402).
    genis = brain.expand(words, prof) if brain.ready(prof) and not p["aynen"] else {}
    queries = list(dict.fromkeys([words, *(genis.get("sorgular") or []), *p["ek_sorgu"]]))
    for q in queries:
        if not (partial is not None and q == words):
            keep(collect.topic_search(q, log, kinds, taz, yer, niyet, meslek, own))
    asked += [w for q in queries for w in collect.plain(q).split() if len(w) > 3]
    res = scan.analyze(finds, prof, topics.load(), fetch, trace_n=5, extra_words=asked, niyet=niyet)
    out = _summary(words, res, log, niyet, hedef, lang, genis, queries, taz=taz, yer=yer)
    if p["yalniz"]:
        out["yalniz"] = p["yalniz"]  # shown with the result: which sources were the whole search
    out["takip"] = yardim.follow_ups(words, niyet, yer, lang)  # optional next questions, never a gate (#402)
    if p["meslek_bilinmiyor"]:  # a field we have no sources for: the neutral path, and one question to learn them
        out["sonraki_yol"] = [*(out.get("sonraki_yol") or []), paths.msg("t_yol_meslek", lang, meslek=p["meslek"])]
    return out


def trail_result(
    words: str,
    prof: dict[str, Any],
    fetch: collect.Fetch,
    pause: bool,
    progress: Callable[[int, int, str], None] | None = None,
) -> dict[str, Any]:
    """The trail finder for one topic line ("who said it first"), in the same result shape as a topic. It runs in
    the quick job's own process (quick.add + _spawn), never inside a request; progress names each source."""
    t = iz.trace(words, fetch, prof.get("dil", "tr"), pause, progress)
    first = t["ilk_gorulen"]
    return {
        "oge": words,
        "baslik": words,
        "niyet": yardim.IZ,
        "bitti": True,
        "iskelet": ["karar", "maddeler", "kaynaklar"],
        **t,
        "karar": t["teslim"]["sozlesme"]["karar"],
        "kaynaklar": [u for u in (first.get("url"), t["ilk_arsiv"].get("url")) if u],
        "bakilamadi": t["teslim"].get("tried_paths", []),
    }


def link_result(
    url: str,
    prof: dict[str, Any],
    fetch: collect.Fetch,
    router: erisim.Router | None = None,
    early: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """One pasted link. `early` gets the page as soon as it is read; the date trace fills in the rest after."""
    lang = prof.get("dil", "tr")
    if scale.host(url) in SOCIAL or any(scale.host(url).endswith("." + s) for s in SOCIAL):
        session.enqueue(url, "social", "quick", lang)
        return {"oge": url, "engel": paths.msg("q_link_x", lang)}
    router = router or erisim.Router(fetch=fetch)  # official -> local -> browser -> archive (Tur 10)
    r = router.read(url, "quick", lang)
    page = router.last_html
    if not r["ok"] and not page and not r.get("yedek"):
        why = r["iz"][-1][1].lower() if r["iz"] else "bos"
        text = paths.msg("q_session", lang, why=why) if r["kuyruk"] else r["not"]
        return {"oge": url, "engel": text, "not": r["not"], "yol": None}
    title = re.search(r"<title[^>]*>([^<]{1,200})", page, re.I)
    desc = re.search(r"<meta[^>]+name=[\"']description[\"'][^>]+content=[\"']([^\"']{1,400})", page, re.I)
    body = r["metin"] or r.get("yedek") or ""
    text = body[:2000] or collect.clean(page, 2000)
    first = body.strip().splitlines()[0][:200] if body.strip() else url
    g = gate.check(text + " | " + (desc.group(1) if desc else ""))  # the shown description is page text too
    item = {
        "url": url,
        "baslik": collect.clean(title.group(1) if title else first, 200),
        "metin": desc.group(1) if desc else body[:400],
    }
    res = {
        "oge": url,
        "baslik": item["baslik"],
        "karar": paths.msg("q_karar_izle", lang),
        "ne_bu": item["metin"][:300],  # #406: nothing is hidden; a suspicious page's text stays, labelled, as data
        "guvenlik": g["karar"],
        "ne": paths.msg("q_link_ok", lang, karar=g["karar"]),
        "kaynaklar": [url],
        "okunan": len(r["metin"]),  # characters of clean text the access network read
        "yol": r["yol"],
        "erisim": r["not"],
        **({"kuyruk": True} if r["kuyruk"] else {}),
    }
    if early:
        early(dict(res))  # the page reaches the card now (#420); the first-seen date follows
    t = provenance.trace(item, fetch)
    res["kanit"] = paths.msg(
        "r_first", lang, url=t["birincil"] or url, tarih=t["ilk_gorulme"] or "?", yollar=", ".join(t["yollar"])
    ).strip(" -")
    res["kaynaklar"] = list(dict.fromkeys(u for u in (t["birincil"], url) if u))
    res["bakilamadi"] = t["bakilamadi"]
    return res


NOTICES = 50  # the notice file keeps the last ones only


def notify(rec: dict[str, Any]) -> None:
    """Completion hook: one line in durum/bildirim.jsonl; the desk reads the last ones on every refresh
    (desk_mount.views radar_bildirim) and shows a notice on any screen (RADAR-UCTAN-UCA 4.1-3)."""
    p = paths.kok("durum", "bildirim.jsonl")
    old = notices(NOTICES * 2)
    if len(old) >= NOTICES * 2:  # trim: rewrite the newest half instead of growing for ever
        with open(p, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in old[-NOTICES:])
    paths.append_jsonl(
        p,
        [
            {
                "zaman": paths.now(),
                "tur": "hizli_tarama",
                "id": rec["id"],
                "durum": rec.get("durum", ""),
                "metin": str(rec.get("metin") or "")[:80],
                "madde": sum(len((s.get("teslim") or {}).get("maddeler", [])) for s in rec.get("sonuclar") or []),
            }
        ],
    )


def notices(n: int = 10) -> list[dict[str, Any]]:
    p = paths.kok("durum", "bildirim.jsonl")
    if not os.path.isfile(p):
        return []
    with open(p, encoding="utf-8") as f:
        rows = [x for x in f.read().splitlines() if x.strip()]
    out = []
    for x in rows[-n:]:
        try:
            out.append(json.loads(x))
        except ValueError:
            continue  # a half-written line from a crash is skipped, never fatal
    return out


def run(rid: str, fetch: collect.Fetch = paths.fetch, pause: bool = True) -> dict[str, Any]:
    rec = next((r for r in paths.read_json(_file(), []) if r.get("id") == rid), None)
    if rec is None:
        raise KeyError(rid)
    start = time.time()
    lines = [s.strip() for s in rec["metin"].splitlines() if s.strip()][:6]
    _update(rid, durum="calisiyor", basladi=paths.now(), ilerleme={"adim": 0, "toplam": len(lines)})
    prof = scan.profile()
    out: list[dict[str, Any]] = []
    first_at: list[float] = []
    # one slot per line, in line order: links land in any order from the pool, the card always shows line order
    slots: list[list[dict[str, Any] | None]] = [[] for _ in lines]
    finished = [False] * len(lines)
    shown = threading.Lock()

    def show(**kw: Any) -> None:  # every result reaches the card as it lands (#420)
        with shown:
            _update(rid, sonuclar=[r for sl in slots for r in sl if r], **kw)

    def step() -> dict[str, Any]:
        return {"adim": sum(finished), "toplam": len(lines)}

    def partial(i: int) -> Callable[[dict[str, Any]], None]:
        def push(res: dict[str, Any]) -> None:  # the quick pass reaches the screen while the full pass runs
            if not first_at and (res.get("teslim") or {}).get("maddeler"):
                first_at.append(round(time.time() - start, 1))
            extra = {"ilk_bulgu_sn": first_at[0]} if first_at else {}
            slots[i] = [res]
            show(ilerleme={**step(), "ne": "ilk"}, **extra)

        return push

    router = erisim.Router(fetch=fetch)  # one router (scorecard, 429 back-off) for every link of this run
    pool = ThreadPoolExecutor(LINK_POOL, thread_name_prefix="hizli-link")
    jobs: list[tuple[int, int, Future[dict[str, Any]]]] = []

    final: set[tuple[int, int]] = set()

    def read_now(i: int, j: int) -> Callable[[dict[str, Any]], None]:
        def put(res: dict[str, Any]) -> None:
            if (i, j) not in final:
                slots[i][j] = res
                show(ilerleme=step())

        return put

    def landed(i: int, j: int, fut: Future[dict[str, Any]]) -> None:
        if fut.exception() is not None:
            return  # raised again below, where the run ends with an error as before
        final.add((i, j))
        slots[i][j] = fut.result()
        finished[i] = all((i, k) in final for k in range(len(slots[i])))
        show(ilerleme=step())

    try:
        for i, line in enumerate(lines):  # links first: they read while the topic lines run below
            urls = provenance.links(line)[:3]
            slots[i] = [None] * len(urls)
            for j, u in enumerate(urls):
                fut = pool.submit(link_result, u, prof, fetch, router, read_now(i, j))
                jobs.append((i, j, fut))
                fut.add_done_callback(lambda f, i=i, j=j: landed(i, j, f))
        for i, line in enumerate(lines):
            if slots[i]:
                continue
            if rec.get("niyet") == yardim.IZ:

                def said(k: int, n: int, src: str, step_no: int = i + 1) -> None:
                    _update(rid, ilerleme={"adim": step_no, "toplam": len(lines), "ne": f"{src} {k}/{n}"})

                slots[i] = [trail_result(line, prof, fetch, pause, said)]
            else:
                slots[i] = [
                    topic_result(
                        line,
                        prof,
                        fetch,
                        pause,
                        rec.get("niyet") or "",
                        rec.get("hedef"),
                        partial(i),
                        rec.get("yalniz"),
                    )  # fmt: skip
                ]
            finished[i] = True
            show(ilerleme=step())
        pool.shutdown(wait=True)  # every link and its card update is done before the final write
        for _i, _j, fut in jobs:
            fut.result()  # a link that raised ends the run with an error, as the serial loop did
        out = [r for sl in slots for r in sl if r]
        for s in out:
            if s.get("teslim") and teslim.log_skeleton(s.get("niyet", ""), s):
                s["iskelet_uyari"] = True  # the same skeleton for three different intents in a row: a note for us
        if rec.get("resim_sayisi"):
            out.append(
                {"oge": f"{rec['resim_sayisi']} \U0001f5bc", "engel": paths.msg("q_image", prof.get("dil", "tr"))}
            )
        name = f"hizli-{time.strftime('%Y-%m-%d')}-{rid[2:]}.md"
        os.makedirs(paths.rapor(), exist_ok=True)
        with open(paths.rapor(name), "w", encoding="utf-8") as f:
            f.write(paths.msg("q_title", prof.get("dil", "tr"), konu=rec["metin"].splitlines()[0][:80]) + "\n\n")
            for s in out:
                f.write(f"## {s.get('baslik') or s['oge']}\n\n")
                for k in ("karar", "ne_bu", "ne", "kanit", "guven", "engel"):
                    if s.get(k):
                        mark = k == "ne_bu" and s.get("guvenlik") == "supheli"  # #406: kept, and said so
                        lbl = f"({paths.msg('q_supheli', prof.get('dil', 'tr'))}) " if mark else ""
                        f.write(f"- {lbl}{s[k]}\n")
                for u in s.get("kaynaklar", []):
                    f.write(f"- {u}\n")
                f.write("\n")
        done = {"adim": len(lines), "toplam": len(lines), "bitti": True, "sure": round(time.time() - start)}
        _update(rid, durum="bitti", sonuclar=out, rapor=name, bitti=paths.now(), ilerleme=done)
    except Exception as e:  # noqa: BLE001 - the record must end, never hang as "running"
        pool.shutdown(wait=True, cancel_futures=True)  # no late card update after the error is written
        out = [r for sl in slots for r in sl if r]
        _update(rid, durum="hata", hata=f"{type(e).__name__}: {str(e)[:200]}", sonuclar=out)
        raise
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
        notify(next((r for r in paths.read_json(_file(), []) if r.get("id") == rid), rec))
    return {"id": rid, "sonuc": len(out)}


if __name__ == "__main__":
    run(sys.argv[1])
