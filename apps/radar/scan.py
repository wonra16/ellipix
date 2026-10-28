"""Radar scan: collect -> drop seen/closed/unethical -> safety gate -> score (rules, + local model if on) ->
clusters -> first source for the strongest -> calibrated scale -> archive, state, report.

    RADAR_KOK=<data>/radar python -I scan.py            nightly
    RADAR_KOK=<data>/radar python -I scan.py --elle     "run radar now" (does not overwrite the nightly report)

Writes only under the data folder (paths.py). Output contract (desk and the cloud scan read the same files):
  <kok>/durum/puan3-<date>[-elle-HHMM].json   scored cards (desk view radar_onemli)
  <kok>/arsiv/<date>.jsonl                    every scored find
  <rapor>/<date>[-elle-HHMM].md               the report
  <kok>/durum/{gorulen,kaynak-karnesi,kaynak-sagligi,oncu}.json, ilk-gorulme-<YYYY-MM>.jsonl, tarama-bitti.txt
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import time
from datetime import date, datetime, timedelta
from typing import Any

if os.path.dirname(os.path.abspath(__file__)) not in sys.path:  # python -I does not add the script folder
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import brain  # noqa: E402
import collect  # noqa: E402
import contests  # noqa: E402
import gate  # noqa: E402
import iscilik  # noqa: E402
import learn  # noqa: E402
import nabiz  # noqa: E402
import outcomes  # noqa: E402
import paths  # noqa: E402
import provenance  # noqa: E402
import scale  # noqa: E402
import session  # noqa: E402
import stars  # noqa: E402
import topics  # noqa: E402
from rota_shared import ozen  # noqa: E402 - paths puts rota_shared on the path

DEFAULT_PROFILE = {"dil": "tr", "ilgi": [], "beyin_modu": "kural"}


def ozen_seviyesi(prof: dict[str, Any]) -> str:
    """The Radar's care level: its own "Kota" select (koru / normal / bol = Hizli / Dengeli / En iyisi), else the
    account default (Settings > Care). OZEN finding 2: the select was saved and read by nothing."""
    return ozen.coz("", prof.get("kota_modu"), paths.hesap_ozeni())[0]


def tavanlar(prof: dict[str, Any]) -> tuple[int, int]:
    """(findings scored, first sources traced): a number the person wrote in the profile wins, else the care table."""
    sev = ozen_seviyesi(prof)
    puan = prof.get("puanlama_tavani") or ozen.deger("radar_puanlama", sev)
    return int(puan), int(prof.get("ilk_kaynak_sayisi") or ozen.deger("radar_ilk_kaynak", sev))


GATE_CHARS = 4000  # the whole page text the gate reads (G-08: was the first 240 chars only)


def sources() -> dict[str, Any]:
    p = topics.sources_file()
    if not os.path.isfile(p):  # first run: the seed pack (generic, no personal accounts)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copyfile(os.path.join(paths.CODE, "seed", "sources.json"), p)
    k = paths.read_json(p, {})
    for key, empty in (("kesif", {}), ("yz_oncelik", {})):
        k.setdefault(key, empty)
    for key in ("haber_aramalari", "reddit", "github_aramalari"):
        k["kesif"].setdefault(key, [])
    return k


def profile() -> dict[str, Any]:
    # hata avi O10: with no Radar language chosen, the desk's (RADAR_DIL, set by desk_mount._env) writes the reports
    desk = {"dil": os.environ["RADAR_DIL"]} if os.environ.get("RADAR_DIL") in ("en", "tr") else {}
    return {**DEFAULT_PROFILE, **desk, **paths.read_json(paths.kok("profil.json"), {})}


def local_news(prof: dict[str, Any], have: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The person's interests as news searches in their own country and language (profile ulke, saved from the
    browser's region on the first quick scan); nothing when the country is unknown or already searched."""
    src = (paths.rules().get("resmi_kaynak") or {}).get(collect.country(prof)) or {}
    if not src or any(h.get("geo") == src["geo"] for h in have):
        return []
    return [{"q": str(w)[:80], "geo": src["geo"], "dil": src["dil"]} for w in (prof.get("ilgi") or [])[:3]]


def open_sources(k: dict[str, Any], v: dict[str, Any]) -> tuple[dict[str, Any], int]:
    """A copy without stopped/cancelled sources (the file itself is not touched)."""
    import copy

    kt, n = copy.deepcopy(k), 0

    def ok(key: str, *text: Any) -> bool:
        return not topics.source_closed(key, v) and not topics.blocked(*text, v=v)

    for name, prefix, get in (
        ("reddit", "reddit:", lambda x: x),
        ("github_aramalari", "github:", lambda x: x),
        ("haber_aramalari", "haber:", lambda x: x["q"]),
        ("youtube_kanallari", "yt:", lambda x: x.get("id", "")),
    ):
        before = len(kt.get(name, []))
        kt[name] = [
            x for x in kt.get(name, []) if ok(prefix + get(x), get(x), x.get("ad", "") if isinstance(x, dict) else "")
        ]
        n += before - len(kt[name])
        lst = kt["kesif"].get(name, []) if name != "youtube_kanallari" else []
        kt["kesif"][name] = [x for x in lst if ok(prefix + x["q"], x["q"])] if lst else lst
    rss = kt["yz_oncelik"].get("rss", [])
    kt["yz_oncelik"]["rss"] = [x for x in rss if ok("rss:" + x.get("ad", ""), x.get("ad", ""))]
    return kt, n + len(rss) - len(kt["yz_oncelik"]["rss"])


def forbidden_fix(text: str, lang: str = "tr") -> tuple[str, int]:
    """Unmeasured 'first in Turkey / nobody did it' claims are replaced by an honest phrase."""
    rx = paths.rules().get("forbidden_claim")
    if not rx:
        return text, 0
    return re.subn(rx, paths.msg("forbidden_repl", lang), text or "", flags=re.I)


def ethics(*texts: str) -> str:
    rx = paths.rules().get("ethics")
    m = re.search(rx, " ".join(t or "" for t in texts), re.I) if rx else None
    return m.group(0).lower() if m else ""


def health(counts: dict[str, int], manual: bool, extra: dict[str, Any] | None = None) -> list[str]:
    """Collector health: 2 runs in a row with 0 finds, or a 5x jump over the recent median, is an alarm line."""
    p = paths.kok("durum", "kaynak-sagligi.json")
    d = paths.read_json(p, {})
    runs = d.setdefault("calismalar", {})
    runs[datetime.now().isoformat(timespec="minutes")] = {**counts, **({"_elle": 1} if manual else {}), **(extra or {})}
    for old in sorted(runs)[:-60]:
        runs.pop(old)
    order = sorted(runs)
    out = []
    for name in counts:
        series = [runs[t][name] for t in order if isinstance(runs[t].get(name), int)]
        zeros = next((i for i, x in enumerate(reversed(series)) if x), len(series))
        if zeros >= 2:
            out.append(paths.msg("h_silent", name=name, n=zeros))
        recent = sorted(series[-8:-1])
        if len(recent) >= 3 and recent[len(recent) // 2] > 0 and series[-1] >= 5 * recent[len(recent) // 2]:
            out.append(paths.msg("h_spike", name=name, n=series[-1], med=recent[len(recent) // 2]))
    d["uyarilar"] = out
    paths.write_json(p, d)
    return out


def analyze(
    finds: list[dict[str, Any]],
    prof: dict[str, Any],
    v: dict[str, Any],
    fetch: collect.Fetch = paths.fetch,
    trace_n: int = 8,
    wayback: bool = True,
    extra_words: list[str] | None = None,
    niyet: str = "",
) -> dict[str, Any]:
    """Score a list of finds. Returns {kartlar, guvenlik, model, gaps}. Used by the nightly scan and quick research."""
    lang = prof.get("dil", "tr")
    taught = learn.profile()
    for x in finds:
        x["koken"] = provenance.origin(x.get("url", ""))
        x["ogrenilen"] = learn.nudge(x["koken"], taught)
    words = sorted(set(scale.profile_words(prof, v)) | {w.lower() for w in extra_words or [] if w.strip()})
    gates = gate.check_many([f"{x['kaynak']} | {x['baslik']} | {x.get('metin', '')[:GATE_CHARS]}" for x in finds])
    counts = {**{k: 0 for k in gate.DECISIONS}, "denetlenemedi": 0}
    for x, g in zip(finds, gates, strict=True):
        counts[g["karar"]] += 1
        counts["denetlenemedi"] += bool(g.get("denetlenemedi"))
        if g["karar"] != "temiz":  # #406: marked, never dropped (the desk's structure guards outward actions)
            x["guvenlik"], x["guvenlik_neden"] = g["karar"], g["neden"]
        why = ethics(x["baslik"], x.get("metin", ""))
        if why and not x.get("elendi"):
            x["elendi"] = "etik: " + why
        x["baslik"] = forbidden_fix(x["baslik"], lang)[0]
        ent = provenance.entities(x.get("url", ""), x.get("metin", ""))
        prim = next((u for u in [x.get("url", "")] + provenance.links(x.get("metin", "")) if scale.is_primary(u)), "")
        if prim or ent["github"] or ent["hf"] or ent["arxiv"]:
            x["birincil_url"] = prim or (
                f"https://github.com/{ent['github'][0]}"
                if ent["github"]
                else f"https://huggingface.co/{ent['hf'][0]}"
                if ent["hf"]
                else f"https://arxiv.org/abs/{ent['arxiv'][0]}"
            )
    model = {}
    if brain.ready(prof):
        model = brain.score([x for x in finds if not x.get("elendi")], prof)
        for x in finds:
            if x["id"] in model:
                x["model_puan"] = model[x["id"]]
    groups = provenance.clusters(finds)
    for gi, g in enumerate(groups):
        for i in g:
            finds[i]["kume"], finds[i]["kume_say"] = gi, len(g)
    cards = scale.score_all(finds, words, lang=lang, niyet=niyet)
    gaps: list[str] = []
    retry: list[str] = []
    for c in [c for c in cards if not c.get("elendi")][:trace_n]:
        t = provenance.trace(c, fetch, wayback)
        c["ilk_kaynak"] = t
        gaps += [f"{c['baslik'][:60]}: {g}" for g in t["bakilamadi"]]
        retry += [f"{c['baslik'][:60]}: {g}" for g in t.get("tekrar", [])]
        if t["birincil"] and not c.get("birincil_url"):
            c["birincil_url"] = t["birincil"]
    if any(c.get("ilk_kaynak", {}).get("birincil") for c in cards):
        # a primary found at the source lifts the evidence cap
        cards = scale.score_all(cards, words, lang=lang, niyet=niyet)
    return {"kartlar": cards, "guvenlik": counts, "model": len(model), "gaps": gaps, "retry": retry, "gruplar": groups}


# the profile's own cap (apps/desk/hesap/routes.py keeps 5 saved intents): every saved intent is scored; cheap,
# because each extra intent re-scores the same finds (no extra source reads, no extra tracing)
MAX_INTENTS = 5


def score_intents(
    picked: list[dict[str, Any]],
    prof: dict[str, Any],
    v: dict[str, Any],
    fetch: collect.Fetch,
    trace_n: int,
    wayback: bool,
    intents: list[str],
) -> tuple[dict[str, Any], list[tuple[str, list[dict[str, Any]]]]]:
    """Score the finds once per saved intent; a card keeps its best score and says which intent gave it (niyet).
    Only the first intent traces first sources; the others reuse what it found. Returns (merged result, runs)."""
    import copy

    first: dict[str, Any] = {}
    runs: list[tuple[str, list[dict[str, Any]]]] = []
    best: dict[str, dict[str, Any]] = {}
    for i, n in enumerate(intents):
        finds = copy.deepcopy(picked)
        if i:
            traced = {c["id"]: c for c in first["kartlar"]}
            for x in finds:
                t = traced.get(x["id"]) or {}
                for k in ("ilk_kaynak", "birincil_url"):
                    if t.get(k):
                        x[k] = t[k]
        res = analyze(finds, prof, v, fetch, 0 if i else trace_n, wayback, niyet=n)
        first = first or res
        runs.append((n, res["kartlar"]))
        for c in res["kartlar"]:
            c["niyet"] = n
            if c["id"] not in best or c["puan_ham"] > best[c["id"]]["puan_ham"]:
                best[c["id"]] = c
    if len(runs) == 1:
        return first, runs
    merged = sorted(best.values(), key=lambda c: (-c["puan"], -c["puan_ham"]))
    return {**first, "kartlar": merged}, runs


def _order(finds: list[dict[str, Any]], karne: dict[str, Any], cap: int, niyet: str = "") -> list[dict[str, Any]]:
    def rate(x: dict[str, Any]) -> float:
        k = karne.get(x["kaynak"]) or {}
        # the card of the scan's own intent (denetim 5, GECE 26): a timeless source is not starved by pulse scores;
        # the old top-level counts were written by N1 scans only, so they stand in for N1 alone
        c = (k.get("niyet") or {}).get(niyet or "notr") or (k if niyet == "N1" else None)
        return 0.5 if not c or c["n"] < 5 else c["iyi"] / c["n"]

    for x in finds:  # U14: how a find was made counts before how loud it was (likes, stars: etki)
        x["iscilik"] = iscilik.notla(f"{x.get('baslik') or ''}\n{x.get('metin') or ''}", str(x.get("url") or ""))
    finds.sort(key=lambda x: (-rate(x), -x["iscilik"]["not"], -float(x.get("etki") or 0)))
    picked, per = [], {}
    for x in finds:
        top = 6 if rate(x) < 0.1 else 15
        if per.get(x["kaynak"], 0) < top:
            picked.append(x)
            per[x["kaynak"]] = per.get(x["kaynak"], 0) + 1
    return picked[:cap]


def progress(step: int, total: int, what: str, **extra: Any) -> None:
    """Hata avi O9: how far the scan is, for the desk (step of total, what runs now, the last run's length)."""
    p = paths.kok("durum", "tarama-ilerleme.json")
    old = paths.read_json(p, {})
    prev = old.get("sure") if old.get("bitti") else old.get("onceki_sure")
    paths.write_json(p, {"adim": step, "toplam": total, "ne": what, "onceki_sure": prev, **extra})


def run(
    manual: bool = False,
    limit: int = 0,
    fetch: collect.Fetch = paths.fetch,
    pause: bool = True,
    wayback: bool = True,
    niyet: str | None = None,
) -> dict[str, Any]:
    start = time.time()
    today = date.today().isoformat()
    k, prof, v = sources(), profile(), topics.load()
    # the person's saved intents (at most MAX_INTENTS), else neutral; "N1" only when a trend scan asks for it
    # (denetim GECE 2). Sources are read once; each intent scores the same finds and a card keeps its best score.
    intents = [niyet] if niyet is not None else [str(x) for x in prof.get("niyetler") or [] if x][:MAX_INTENTS] or [""]
    niyet = intents[0]
    lang = prof.get("dil", "tr")
    log = collect.Log(fetch, pause)
    try:  # the 6/24/48 h checkpoints that fell due since the desk last ran them
        nabiz.remeasure(fetch, pause=pause)
    except (OSError, ValueError, KeyError) as e:
        log.errors.append(f"nabiz: {type(e).__name__}")
    kt, closed = open_sources(k, v)
    kt["haber_aramalari"] = list(kt.get("haber_aramalari") or []) + local_news(prof, kt.get("haber_aramalari") or [])
    counts: dict[str, int] = {}
    finds: list[dict[str, Any]] = []
    # Reddit is a signal (verified at the first source); read by default as it always was, a refusal goes to the
    # own-session queue (TARAMA-MUTABAKAT T14). The person can switch it off (profile reddit_acik = false).
    jobs = list(collect.NIGHTLY) + ([("Reddit", collect.reddit)] if prof.get("reddit_acik", True) else [])
    # #126 "only these sources" (profile yalniz_kaynaklar): only the picked kinds run; a picked site keeps a find
    # from any feed whose link is on it. A bad pick stops nothing: it is ignored with a health line.
    try:
        own_kinds, own_sites = collect.only_these(prof.get("yalniz_kaynaklar"))
    except ValueError as e:
        own_kinds, own_sites = [], []
        log.errors.append(f"yalniz_kaynaklar: {str(e)[:60]}")
    if own_kinds or own_sites:
        jobs = [(n, f) for n, f in jobs if collect.NIGHTLY_KIND.get(n) in own_kinds or own_sites]
    steps = len(jobs) + 2  # the sources, then scoring, then the report
    progress(0, steps, "")
    for i, (name, fn) in enumerate(jobs):
        progress(i + 1, steps, name)
        try:
            got = fn(kt, log)
        except Exception as e:  # noqa: BLE001 - one broken collector must not stop the night
            log.errors.append(f"{name}: {type(e).__name__}: {str(e)[:80]}")
            got = []
        if own_kinds or own_sites:
            got = [x for x in got if collect.NIGHTLY_KIND.get(name) in own_kinds or collect.under(x["url"], own_sites)]
        counts[name] = len(got)
        finds += got
    seen = paths.read_json(paths.kok("durum", "gorulen.json"), {})
    uniq: dict[str, dict[str, Any]] = {}
    for x in finds:
        if x["baslik"] and x["id"] not in seen and x["id"] not in uniq:
            uniq[x["id"]] = x
    finds = list(uniq.values())
    total_new = len(finds)
    finds = [x for x in finds if not topics.blocked(x["baslik"], x.get("metin", ""), x.get("url", ""), v=v)]
    dropped_topic = total_new - len(finds)
    stamp = datetime.now().isoformat(timespec="minutes")
    paths.append_jsonl(
        paths.kok("durum", f"ilk-gorulme-{today[:7]}.jsonl"),
        [
            {"id": x["id"], "zaman": stamp, "kaynak": x["kaynak"], "baslik": x["baslik"][:200], "url": x.get("url", "")}
            for x in finds
        ],
    )
    karne = paths.read_json(paths.kok("durum", "kaynak-karnesi.json"), {})
    puan_tavani, ilk_kaynak = tavanlar(prof)
    picked = _order(finds, karne, limit or puan_tavani, niyet)
    progress(steps - 1, steps, "puan")
    res, runs = score_intents(picked, prof, v, fetch, ilk_kaynak, wayback, intents)
    cards = res["kartlar"]
    for c in cards:
        c.setdefault("ilk", (c.get("ilk_kaynak") or {}).get("ilk_gorulme") or c.get("tarih") or stamp)
    for c in [c for c in cards if not c.get("elendi")][:5]:  # T5: what people ask for / complain about, as counts
        try:
            t = outcomes.hn_reactions(c.get("url", ""), log)
        except (ValueError, KeyError):
            t = None
        if t:
            c["tepki"] = t
    stars.update(cards)  # #269-2: stars a day
    nabiz.labels(cards, niyet)  # attention labels only, never a score (RADAR-ESIK-ANALIZI-24EKI section 7)
    nabiz.track(cards)  # re-measured at 6, 24 and 48 hours
    stars.mark_missed(cards, stars.newsletters(log))  # #269-2: what three public newsletters did not carry
    try:  # #269-3: AI competitions calendar (public data); closing soon + your interests -> Today
        rows = contests.collect_all(log)
        contests.to_today(rows, scale.profile_words(prof, {"konular": []}), lang=lang)
    except (ValueError, KeyError) as e:
        log.errors.append(f"contests: {type(e).__name__}")
    good = {c["id"] for c in cards if c["puan"] >= 6 and not c.get("elendi")}
    for n, scored in runs:  # each intent keeps its own source card (denetim 5, GECE 26)
        ok = {c["id"] for c in scored if c["puan"] >= 6 and not c.get("elendi")}
        for c in scored:
            s = karne.setdefault(c["kaynak"], {"n": 0, "iyi": 0})
            if n == "N1":  # the old top-level counts stay pulse-only
                s["n"] += 1
                s["iyi"] += int(c["id"] in ok)
            s["son"] = today
            t = s.setdefault("niyet", {}).setdefault(n or "notr", {"n": 0, "iyi": 0})
            t["n"] += 1
            t["iyi"] += int(c["id"] in ok)
    paths.write_json(paths.kok("durum", "kaynak-karnesi.json"), karne)
    oncu = provenance.pioneer_update(
        paths.read_json(paths.kok("durum", "oncu.json"), {}), [[cards[i] for i in g] for g in _regroup(cards)], good
    )
    paths.write_json(paths.kok("durum", "oncu.json"), oncu)
    for c in cards:
        seen[c["id"]] = today
    edge = (date.today() - timedelta(days=30)).isoformat()
    paths.write_json(paths.kok("durum", "gorulen.json"), {i: d for i, d in seen.items() if d >= edge})
    gate_alarm = gate.health(res["guvenlik"])
    alarms = health(counts, manual, {"_kapi": {**res["guvenlik"], "alarm": gate_alarm}})
    suffix = f"-elle-{datetime.now():%H%M}" if manual and os.path.exists(paths.rapor(today + ".md")) else ""
    paths.append_jsonl(paths.kok("arsiv", today + ".jsonl"), [_slim(c) for c in cards])
    paths.write_json(paths.kok("durum", f"puan3-{today}{suffix}.json"), [_slim(c) for c in cards])
    meta = {
        "toplanan": sum(counts.values()),
        "yeni": total_new,
        "elendi_konu": dropped_topic,
        "kapali_kaynak": closed,
        "guvenlik": res["guvenlik"],
        "model": res["model"],
        "sure": time.time() - start,
        "gaps": log.gaps + res["gaps"],
        "retry": log.retry + res["retry"],
        "errors": log.errors,
        "alarms": alarms,
        "gate_alarm": gate_alarm,
        "oneri": oncu.get("oneri", []),
    }
    progress(steps, steps, "rapor")
    name = write_report(cards, meta, today + suffix, lang)
    outcomes.run(fetch, pause)  # T4: snapshots of the tools the person tracks
    if date.today().weekday() == 6 and not manual:
        import insights

        insights.weekly_report(lang)  # Sunday: "what you missed this week"
    progress(steps, steps, "", bitti=True, sure=round(time.time() - start))
    with open(paths.kok("durum", "tarama-bitti.txt"), "w", encoding="utf-8") as f:
        f.write(paths.now())
    return {"rapor": name, "kartlar": len(cards), **{k: meta[k] for k in ("toplanan", "yeni", "guvenlik", "alarms")}}


def _regroup(cards: list[dict[str, Any]]) -> list[list[int]]:
    by: dict[int, list[int]] = {}
    for i, c in enumerate(cards):
        if "kume" in c:
            by.setdefault(int(c["kume"]), []).append(i)
    return list(by.values())


SLIM = (
    "id kaynak baslik url metin etki ulke tarih puan puan_ham aralik olcut kanit_satiri en_zayif sinyal birincil "
    "birincil_url tartismali model_puan kume kume_say ilk_kaynak guvenlik guvenlik_neden elendi ilk koken "
    "ogrenilen tepki ivme kacirilan bultende_yok esles niyet nabiz iscilik"
).split()


def _slim(c: dict[str, Any]) -> dict[str, Any]:
    return {k: c[k] for k in SLIM if k in c}


def write_report(cards: list[dict[str, Any]], meta: dict[str, Any], stem: str, lang: str = "tr") -> str:
    m = lambda key, **kw: paths.msg(key, lang, **kw)  # noqa: E731
    shown = [c for c in cards if not c.get("elendi")]
    n = len(shown) or 1
    g = meta["guvenlik"]
    lines = [
        m("r_title", tarih=stem[:10]),
        "",
        m(
            "r_counts",
            toplanan=meta["toplanan"],
            puanlanan=len(cards),
            etik=sum(1 for c in cards if str(c.get("elendi", "")).startswith("etik")),
            dk=round(meta["sure"] / 60),
        ),
        m(
            "r_new",
            yeni=meta["yeni"],
            beyin=m("r_brain_local", n=meta["model"]) if meta["model"] else m("r_brain_rules"),
        ),
        m("r_gate", **{k: g.get(k, 0) for k in (*gate.DECISIONS, "denetlenemedi")}),
        m(
            "r_scale",
            p8=round(100 * sum(1 for c in shown if c["puan"] >= 8) / n),
            p9=round(100 * sum(1 for c in shown if c["puan"] >= 9) / n),
            prim=round(100 * sum(1 for c in shown if c.get("birincil")) / n),
            tart=sum(1 for c in shown if c.get("tartismali")),
        ),
        "",
    ]
    if meta.get("gate_alarm"):
        lines += [m("r_alarm_gate"), "", "- " + meta["gate_alarm"], ""]
    if meta.get("alarms"):
        lines += [m("r_alarm_src"), ""] + ["- " + a for a in meta["alarms"]] + [""]
    lines += [m("r_strong"), ""]
    top = [c for c in shown if c["puan"] >= 6][:25]
    for c in top:
        badge = (m("r_signal") if c.get("sinyal") else "") + (m("r_disputed") if c.get("tartismali") else "")
        weak = c["kanit_satiri"][list(scale.WEIGHTS).index(c["en_zayif"])] if c.get("kanit_satiri") else ""
        lines.append(
            m(
                "r_card",
                puan=c["puan"],
                baslik=c["baslik"],
                lo=c["aralik"][0],
                hi=c["aralik"][1],
                rozet=badge,
                kanit=weak,
            )
        )
        lines.append(f"  - {c['kaynak']} \u00b7 {c.get('url', '')}")
        t = c.get("ilk_kaynak")
        if t and t.get("ilk_gorulme"):
            lines.append(
                m(
                    "r_first",
                    url=t.get("birincil") or c.get("url", ""),
                    tarih=t["ilk_gorulme"],
                    yollar=", ".join(f"{k} {v}" for k, v in t["yollar"].items()),
                )
            )
        elif t:
            lines.append(m("r_first_none", neden="; ".join(t["bakilamadi"]) or "-"))
        if int(c.get("kume_say") or 1) > 1:
            same = [x.get("url", "") for x in cards if x.get("kume") == c.get("kume") and x is not c][:4]
            lines.append(m("r_seen_in", n=c["kume_say"], urls=" \u00b7 ".join(same)))
    if not top:
        lines.append(m("r_none"))
    lines.append("")
    regions: dict[str, list[dict[str, Any]]] = {}
    for c in shown:
        r = re.search(r"\[([A-Z]{2})\]$", c["kaynak"])
        if r:
            regions.setdefault(r.group(1), []).append(c)
    if regions:
        lines += [m("r_regions"), ""]
        for r, lst in sorted(regions.items()):
            lines += [f"- **{r}**: " + " \u00b7 ".join(f"[{x['puan']}] {x['baslik'][:70]}" for x in lst[:3])]
        lines.append("")
    if meta.get("oneri"):
        lines += (
            [m("r_pioneer"), ""]
            + [
                m(
                    "r_pioneer_line",
                    kaynak=o["kaynak"],
                    ilk=o["ilk"],
                    isabet=round(100 * o["isabet"]),
                    gun=o["onde_gun"],
                )
                for o in meta["oneri"]
            ]
            + [""]
        )
    waiting = [x for x in session.summary()["siteler"] if x["bekleyen"]]
    if waiting:
        lines += (
            [m("r_session"), ""]
            + [
                m("r_session_line", host=x["host"], n=x["bekleyen"], onay=m("s_state_" + (x["onay"] or "bekliyor")))
                for x in waiting
            ]
            + [""]
        )
    if meta.get("retry"):
        lines += [m("r_retry"), ""] + [f"- {x}" for x in dict.fromkeys(meta["retry"])][:20] + [""]
    if meta.get("gaps"):
        seen: dict[str, int] = {}
        for x in meta["gaps"]:
            seen[x] = seen.get(x, 0) + 1
        lines += (
            [m("r_gaps"), ""] + [f"- {x}" + (f" (x{n})" if n > 1 else "") for x, n in list(seen.items())[:30]] + [""]
        )
    text = "\n".join(forbidden_fix(s, lang)[0] for s in lines)
    os.makedirs(paths.rapor(), exist_ok=True)
    with open(paths.rapor(stem + ".md"), "w", encoding="utf-8") as f:
        f.write(text)
    return stem + ".md"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Ellipix Radar scan")
    ap.add_argument("--elle", action="store_true", help="manual run (keeps the nightly report)")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    manual = a.elle or bool(os.environ.get("RADAR_ELLE"))
    out = run(manual=manual, limit=a.limit)
    sys.stdout.write(f"{out}\n")
    while manual and take_queued():  # a scan asked for while this one ran starts now, in the same process
        out = run(manual=True, limit=a.limit)
        sys.stdout.write(f"{out}\n")


def take_queued() -> bool:
    """The one waiting manual scan, with its own language; the lock is renewed so the desk keeps "running"."""
    q = paths.kok("durum", "elle-sira.json")
    job = paths.read_json(q, {})
    if int(job.get("bekleyen", 0)) <= 0:
        return False
    paths.write_json(q, {"bekleyen": 0, "zaman": paths.now()})
    paths.write_json(paths.kok("durum", "elle-ayar.json"), {"ayar": job.get("ayar"), "zaman": paths.now()})
    if job.get("dil") in ("en", "tr"):
        os.environ["RADAR_DIL"] = job["dil"]
    with open(paths.kok("durum", ".elle_tarama"), "w", encoding="utf-8") as f:
        f.write(f"{paths.now()} {os.getpid()}")
    return True


if __name__ == "__main__":
    main()
