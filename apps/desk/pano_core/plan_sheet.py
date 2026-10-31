"""The plan sheet (owner 28 Oct): one page that shows a plan at a glance, drawn by the desk (HTML/CSS, no model).

Top: the intent sentence, the feeling, the final output and "done when". Then the steps as a grid, each with who
(you / agent), what, what comes out, how it is checked and the tool; the research note when there is one; one cost
line. No ids and no internal words. The same data gives PLAN.md, and the conversation (questions, answers, research
note) gives konusma.md; on approval the three land in the project folder's plan/ (``write``), the picture next to
them when a headless browser is there (pano_core.yapim.png_write, in the background).
"""

from __future__ import annotations

import html
import json
import re
import threading
from pathlib import Path
from typing import Any

from rota_shared import yetenek

from pano_core.is_tohumu import SONRA

MESSAGES = Path(__file__).resolve().parents[1] / "messages.json"
PNG_IN_BACKGROUND = True  # tests turn it off: no browser starts under pytest
FILES = ("PLAN.md", "plan-sayfasi.html", "konusma.md")


def _words(lang: str) -> dict[str, str]:
    with open(MESSAGES, encoding="utf-8") as f:
        d = json.load(f)
    return {**d["tr"], **(d.get(lang) or {})} if lang != "tr" else d["tr"]


def _tool(k: dict[str, Any]) -> str:
    nasil = str((k.get("satirlar") or {}).get("nasil") or "")
    if k.get("yetenekler") and ":" in nasil:
        return re.sub(r"\s*\([^)]*\)", "", nasil.split(":", 1)[1]).strip()
    return str((k.get("tahmin") or {}).get("arac") or "")


def tool_text(i: dict[str, Any], w: dict[str, str]) -> str:
    """The step's tool line: the chosen catalog tools, each with free / paid when the price is known (an unchecked
    one says nothing) and, for one that is connected (MCP, API, model), whether it is connected now; "agent picked"
    when the agent chose them. A making step nothing confident fits: "picked on the research card". A thinking,
    brief or check step (tool_state yok): no line. An older plan (no tool_state): the old line."""
    st = i.get("tool_state") or ""
    if not i.get("tools"):
        if st == "arastirmada":
            return w["ps_tool_later"]
        return "" if st else str(i.get("tool") or "")

    def tool_label(t: dict[str, Any]) -> str:
        ek = [w["ps_" + t["free"]]] if t["free"] in ("free", "paid") else []
        if t["connectable"]:
            ek.append(w["ps_connected" if t["connected"] else "ps_not_connected"])
        elif not t.get("installed", True):
            ek.append(w["ps_not_installed"])
        return t["name"] + (" (" + " \u00b7 ".join(ek) + ")" if ek else "")

    return ", ".join(tool_label(t) for t in i["tools"]) + (f" \u00b7 {w['ps_agent_picked']}" if st == "ajan" else "")


def answer(q: dict[str, Any]) -> str:
    """The person's answer as they would say it: a ready option loses its "(recommended)" mark."""
    c = str(q.get("cevap") or "")
    return re.sub(r"\s*\([^)]*\)$", "", c) if c in (q.get("secenekler") or []) else c


def _bar_rows(p: dict[str, Any]) -> list[dict[str, Any]]:
    """The job's measured bar as numbers (pano_core.ring): only the rows that have a number to say."""
    from pano_core import ring  # noqa: PLC0415 - ring reads the card core

    r = ring.bul(str(p.get("hayal") or ""), str(p.get("tur") or ""))
    return [
        {"name": s["ad"], "bar": s["cita"]}
        for s in ring.ekran(r)["satirlar"]
        if isinstance(s.get("cita"), dict) and s["cita"].get("tr")
    ]


def data(p: dict[str, Any], version: int = 0) -> dict[str, Any]:
    """What the sheet shows for one version (0 = the latest)."""
    V = p.get("surumler") or [{}]
    v = V[version - 1] if 0 < version <= len(V) else V[-1]
    kart = v.get("kart") or {}
    cevap = {
        q.get("alan"): answer(q)
        for q in p.get("sorular") or []
        if q.get("alan") and q.get("cevap") and not SONRA.search(yetenek.anahtar(str(q["cevap"])))
    }
    nt = kart.get("netlesme") or {}
    steps = [
        {
            "name": str(a.get("ad") or ""),
            "items": [
                {
                    "who": "you" if k.get("kim") == "sahip" else "agent",
                    "what": str(k.get("ne") or ""),
                    "out": str(k.get("cikti") or (k.get("rehber") or {}).get("cikti") or ""),
                    "check": str(k.get("olcut") or ""),
                    "tool": _tool(k),
                    "tool_state": str(k.get("arac_durumu") or ""),
                    "producer_missing": bool(k.get("uretici_yok")),
                    "way_note": bool(k.get("yol_notu")),
                    "why": str(((k.get("araclar") or [{}])[0]).get("neden") or ""),
                    "tools": [
                        {
                            "name": str(t.get("ad") or "").split(" (")[0][:60],
                            "kind": str(t.get("tur") or ""),
                            "free": str(t.get("ucret") or "not_checked"),
                            "connected": bool(t.get("bagli")),
                            "connectable": bool(t.get("baglanir")),
                            "installed": t.get("kurulu", True) is not False,
                        }
                        for t in k.get("araclar") or []
                    ],
                }
                for k in a.get("kalemler") or []
            ],
        }
        for a in kart.get("asamalar") or []
    ]
    top = kart.get("toplam") or {}
    return {
        "intent": str(nt.get("cumle") or p.get("hayal") or ""),
        "feeling": str(cevap.get("his") or nt.get("his") or ""),
        "output": str(cevap.get("cikti") or nt.get("son_cikti") or ""),
        "audience": str(cevap.get("kitle") or nt.get("kim_icin") or ""),
        "techniques": [dict(t) for t in kart.get("teknik") or []],
        "bar": [str(x) for x in kart.get("tohum_cita") or []],
        "bar_rows": _bar_rows(p),
        "line": (kart.get("hat") or {}).get("baslik"),
        "writer": kart.get("yazan") or None,
        "conflicts": list(kart.get("celiski") or []),
        "way": str(kart.get("yol") or "karma"),
        "draft": str(kart.get("ornek") or ""),
        "done_when": str(cevap.get("bitti") or (kart.get("olcu") or {}).get("ne") or ""),
        "steps": steps,
        "research": p.get("research") or kart.get("research") or None,
        "master": {f: str(v) for f, v in (kart.get("usta") or {}).items() if f in MASTER and str(v).strip()},
        "notes": [str(n) for n in kart.get("degisiklik_istekleri") or []],
        "closed_pack": kart.get("closed_pack") or kart.get("paket_kapali"),
        "cost": round(float(top.get("tl") or 0)),
        "price_date": str((kart.get("fiyat_tablosu") or {}).get("tarih") or ""),
        "version": v.get("no") or len(V),
        "versions": len(V),
        "date": str(v.get("tarih") or "")[:10],
    }


CSS = """
:root{--ink:#1d2430;--soft:#5b6472;--line:#d9d4ca;--paper:#fbf8f2;--agent:#e0a526;--you:#1d2430}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.45 system-ui,sans-serif}
.ps{padding:20px 16px;max-width:1180px;margin:0 auto}
.ps-kicker{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--soft)}
.ps-intent{font-size:21px;line-height:1.3;margin:6px 0 14px;font-weight:600}
.ps-top{display:grid;grid-template-columns:1fr;gap:8px;margin:0 0 16px}
.ps-cell{border:1px solid var(--line);border-radius:8px;padding:8px 10px;background:#fff}
.ps-cell b{display:block;font-size:12px;color:var(--soft);font-weight:600}
.ps-unset{color:var(--soft);font-style:italic}
.ps-closed{border-left:3px solid var(--agent);padding:6px 10px;margin:0 0 14px;background:#fff}
.ps-steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr;gap:10px;counter-reset:s}
.ps-flow{list-style:none;margin:0 0 16px;padding:0;display:flex;flex-wrap:wrap;gap:6px 0;align-items:stretch}
.ps-flow li{display:flex;align-items:center;font-size:12px;font-weight:600}
.ps-flow li+li::before{content:"\\2192";color:var(--soft);padding:0 6px}
.ps-node{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--line);border-radius:999px;padding:3px 9px;background:#fff}
.ps-node i{width:9px;height:9px;display:inline-block;background:var(--agent);border-radius:2px}
.ps-node i.you{background:var(--you);border-radius:50%}
.ps-pack{display:grid;grid-template-columns:1fr;gap:10px;margin:0 0 16px}
.ps-pack>div{border:1px solid var(--line);border-radius:8px;background:#fff;padding:10px}
.ps-pack h2{margin:0 0 6px;font-size:13px}.ps-pack ul{margin:0;padding-left:16px;font-size:13px}
.ps-warn{border-left:3px solid #b3261e;padding:6px 10px;margin:0 0 14px;background:#fff}
.ps-warn ul{margin:4px 0 0;padding-left:16px}.ps-tag{font-size:12px;color:var(--soft);margin:0 0 10px}
.ps-step{border:1px solid var(--line);border-radius:8px;background:#fff;padding:10px;counter-increment:s}
.ps-step h3{margin:0 0 6px;font-size:15px}
.ps-step h3::before{content:counter(s,decimal-leading-zero) "  ";color:var(--soft)}
.ps-item{border-top:1px dashed var(--line);padding-top:6px;margin-top:6px}
.ps-item:first-of-type{border-top:0;margin-top:0}
.ps-who{display:inline-block;font-size:11px;font-weight:700;border-radius:4px;padding:1px 6px;margin-bottom:4px}
.ps-who-agent{background:var(--agent);color:#1d2430}.ps-who-you{background:var(--you);color:#fff}
.ps-what{font-weight:600}.ps-line{font-size:13px;color:var(--soft)}.ps-line b{color:var(--ink);font-weight:600}
.ps-sec{margin-top:16px}.ps-sec h2{font-size:15px;margin:0 0 6px}.ps-sec ul{margin:0;padding-left:18px}
.ps-cost{margin-top:14px;font-size:13px;color:var(--soft)}.ps-foot{margin-top:18px;font-size:12px;color:var(--soft)}
a{color:inherit;overflow-wrap:anywhere}
@media (min-width:600px){.ps{padding:24px}.ps-top,.ps-steps,.ps-pack{grid-template-columns:1fr 1fr}}
@media (min-width:900px){.ps-top,.ps-steps{grid-template-columns:repeat(4,1fr)}}
"""  # noqa: E501 (CSS text)


MASTER = ("en_iyi", "ham", "yontem", "kanit")  # the master's brief (owner 29 Oct): the steps were written from it


def _item_lines(i: dict[str, Any], w: dict[str, str]) -> list[tuple[str, str]]:
    return [
        ("ps_out", i["out"]),
        ("ps_check", i["check"]),
        ("ps_tool", tool_text(i, w)),
        ("ps_tool_why", i.get("why") or ""),
        ("ps_producer", w["ps_producer_missing"] if i.get("producer_missing") else ""),
        ("ps_way", w["ps_way_note"] if i.get("way_note") else ""),
    ]


def _bar_lines(d: dict[str, Any], lang: str) -> list[str]:
    rows = [f"{(r['name'] or {}).get(lang, '') if isinstance(r['name'], dict) else r['name']}: {r['bar'].get(lang, '')}"
            for r in d.get("bar_rows") or []]  # fmt: skip
    return [*(d.get("bar") or []), *rows]


def _writer_line(d: dict[str, Any], w: dict[str, str]) -> str:
    y = d.get("writer")
    if not y:
        return w["ps_written_ready"]
    return w["ps_written_agent"].format(ad=y.get("ad", ""), model=f" ({y['model']})" if y.get("model") else "")


def _conflict_lines(d: dict[str, Any], w: dict[str, str]) -> list[str]:
    return [w["ps_cel_" + c["kod"]].format(**c) for c in d.get("conflicts") or [] if "ps_cel_" + str(c.get("kod")) in w]


def html_page(d: dict[str, Any], lang: str = "tr") -> str:
    """The sheet as one standalone page (shown in the desk, saved as plan-sayfasi.html)."""
    w, e = _words(lang), html.escape

    def deger(v: str) -> str:
        return e(v) if v.strip() else f'<span class="ps-unset">{e(w["ps_unset"])}</span>'

    ust = "".join(
        f'<div class="ps-cell"><b>{e(w[k])}</b>{deger(d[f])}</div>'
        for k, f in (("ps_feeling", "feeling"), ("ps_output", "output"), ("ps_done", "done_when"),
                     ("ps_audience", "audience"))
    )  # fmt: skip
    adim = "".join(
        f'<li class="ps-step"><h3>{e(s["name"])}</h3>'
        + "".join(
            f'<div class="ps-item"><span class="ps-who ps-who-{i["who"]}">{e(w["ps_" + i["who"]])}</span>'
            f'<div class="ps-what">{e(i["what"])}</div>'
            + "".join(f'<div class="ps-line"><b>{e(w[k])}:</b> {e(v)}</div>' for k, v in _item_lines(i, w) if v)
            + "</div>"
            for i in s["items"]
        )
        + "</li>"
        for s in d["steps"]
    )
    r = d.get("research") or {}
    if r.get("note") or r.get("sources"):
        dot = " \u00b7 "
        kay = "".join(
            f"<li>{e(x['title'] or x['link'])}{dot + e(x['what']) if x['what'] else ''}"
            + (
                f' \u00b7 <a href="{e(x["link"])}">{e(x["link"])}</a>'
                if x["link"].startswith(("http://", "https://"))
                else ""
            )
            + "</li>"
            for x in r.get("sources") or []
        )
        arastirma = f"<p>{e(r.get('note') or '')}</p><ul>{kay}</ul>"
    else:
        arastirma = f"<p>{e(w['ps_research_none'])}</p>"
    notlar = (
        f'<section class="ps-sec"><h2>{e(w["ps_notes"])}</h2><ul>'
        + "".join(f"<li>{e(n)}</li>" for n in d["notes"])
        + "</ul></section>"
        if d["notes"]
        else ""
    )
    akis = "".join(
        f'<li><span class="ps-node"><span>{n:02d}</span> {e(s["name"])} '
        + "".join(f'<i class="{"you" if i["who"] == "you" else ""}" aria-hidden="true"></i>' for i in s["items"])
        + "</span></li>"
        for n, s in enumerate(d["steps"], 1)
    )
    teknik = "".join(f"<li><b>{e(t.get('ad', ''))}:</b> {e(t.get('ne', ''))}</li>" for t in d.get("techniques") or [])
    cita = "".join(f"<li>{e(x)}</li>" for x in _bar_lines(d, lang))
    paket = (
        '<section class="ps-pack">'
        + (f'<div data-ps="teknik"><h2>{e(w["ps_tech"])}</h2><ul>{teknik}</ul></div>' if teknik else "")
        + (
            f'<div data-ps="cita"><h2>{e(w["ps_bar"])}</h2><ul>{cita}</ul>'
            f'<p class="ps-line">{e(w["ps_bar_note"])}</p></div>'
            if cita
            else ""
        )
        + "</section>"
    )
    cel = _conflict_lines(d, w)
    uyari = (
        f'<div class="ps-warn" role="alert" data-ps="celiski"><b>{e(w["ps_conflict"])}</b><ul>'
        + "".join(f"<li>{e(x)}</li>" for x in cel)
        + "</ul></div>"
        if cel
        else ""
    )
    etiket = " \u00b7 ".join(
        x
        for x in (
            f"{e(w['ps_line'])}: {e(d['line'].get(lang) or d['line'].get('tr', ''))}"
            if isinstance(d.get("line"), dict)
            else "",
            f"{e(w['ps_way'])}: {e(w['ps_way_' + d.get('way', 'karma')])}",
            e(_writer_line(d, w)),
        )
        if x
    )
    taslak = (
        f'<section class="ps-sec"><h2>{e(w["ps_draft"])}</h2><p>{e(d["draft"])}</p></section>' if d.get("draft") else ""
    )
    usta = d.get("master") or {}
    usta_html = (
        f'<section class="ps-sec ps-master"><h2>{e(w["ps_master"])}</h2>'
        + "".join(f'<div class="ps-line"><b>{e(w["ps_m_" + f])}:</b> {e(usta[f])}</div>' for f in MASTER if f in usta)
        + "</section>"
        if usta
        else ""
    )
    kapali = d.get("closed_pack")
    closed_key = "ps_closed_tohum" if (kapali or {}).get("hazir") else "ps_closed"
    closed_line = f'<p class="ps-closed">{e(w[closed_key].format(baslik=kapali["baslik"]))}</p>' if kapali else ""
    maliyet = e(w["ps_cost"].format(tl=d["cost"], tarih=d["price_date"]))
    return (
        f'<!doctype html><html lang="{e(lang)}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(w["ps_title"])}</title>'
        f'<style>{CSS}</style></head><body><main class="ps" data-version="{d["version"]}">'
        f'<div class="ps-kicker">{e(w["ps_title"])} \u00b7 {e(w["ps_version"].format(n=d["version"]))}</div>'
        f'<h1 class="ps-intent">{e(d["intent"])}</h1><p class="ps-tag" data-ps="etiket">{etiket}</p>'
        f'<div class="ps-top">{ust}</div>{closed_line}{uyari}'
        f'<section><h2 class="ps-kicker">{e(w["ps_flow"])}</h2><ol class="ps-flow" data-ps="akis">{akis}</ol></section>'
        f"{paket}{usta_html}{taslak}"
        f'<section><h2 class="ps-kicker">{e(w["ps_steps"])}</h2><ol class="ps-steps">{adim}</ol></section>'
        f'<section class="ps-sec ps-research"><h2>{e(w["ps_research"])}</h2>{arastirma}</section>{notlar}'
        f'<p class="ps-cost">{maliyet}</p><p class="ps-foot">{e(w["ps_footer"].format(tarih=d["date"]))}</p>'
        "</main></body></html>"
    )


def markdown(d: dict[str, Any], lang: str = "tr") -> str:
    """PLAN.md: the same sheet as plain text."""
    w = _words(lang)
    L = [
        f"# {w['ps_title']} \u00b7 {w['ps_version'].format(n=d['version'])}",
        "",
        f"**{w['ps_intent']}:** {d['intent']}",
        "",
    ]
    for k, f in (
        ("ps_feeling", "feeling"),
        ("ps_output", "output"),
        ("ps_done", "done_when"),
        ("ps_audience", "audience"),
    ):
        L.append(f"- **{w[k]}:** {d[f] or w['ps_unset']}")
    if d.get("closed_pack"):
        key = "ps_closed_tohum" if d["closed_pack"].get("hazir") else "ps_closed"
        L += ["", w[key].format(baslik=d["closed_pack"]["baslik"])]
    L += ["", _writer_line(d, w)]
    if d.get("techniques"):
        L += ["", f"## {w['ps_tech']}", "", *[f"- **{t.get('ad', '')}:** {t.get('ne', '')}" for t in d["techniques"]]]
    if _bar_lines(d, lang):
        L += ["", f"## {w['ps_bar']}", "", *[f"- {x}" for x in _bar_lines(d, lang)], "", w["ps_bar_note"]]
    if _conflict_lines(d, w):
        L += ["", f"## {w['ps_conflict']}", "", *[f"- {x}" for x in _conflict_lines(d, w)]]
    if d.get("draft"):
        L += ["", f"## {w['ps_draft']}", "", d["draft"]]
    if d.get("master"):
        L += [
            "",
            f"## {w['ps_master']}",
            "",
            *[f"- {w['ps_m_' + f]}: {d['master'][f]}" for f in MASTER if f in d["master"]],
        ]
    L += ["", f"## {w['ps_steps']}"]
    for n, s in enumerate(d["steps"], 1):
        L += ["", f"### {n}. {s['name']}"]
        for i in s["items"]:
            L.append(f"- **{w['ps_' + i['who']]}:** {i['what']}")
            L += [f"  - {w[k]}: {v}" for k, v in _item_lines(i, w) if v]
    L += ["", f"## {w['ps_research']}", "", _research_md(d.get("research"), w)]
    if d["notes"]:
        L += ["", f"## {w['ps_notes']}", "", *[f"- {n}" for n in d["notes"]]]
    L += ["", w["ps_cost"].format(tl=d["cost"], tarih=d["price_date"]), ""]
    return "\n".join(L)


def _research_md(r: Any, w: dict[str, str]) -> str:
    if not isinstance(r, dict) or not (r.get("note") or r.get("sources")):
        return w["ps_research_none"]
    kay = [
        f"- {x['title'] or x['link']}"
        + (f" \u00b7 {x['what']}" if x["what"] else "")
        + (f" \u00b7 {x['link']}" if x["link"] else "")
        for x in r.get("sources") or []
    ]
    return "\n".join([str(r.get("note") or ""), "", *kay]).strip()


def conversation(p: dict[str, Any], lang: str = "tr") -> str:
    """konusma.md: the sentence, every question with its answer and the research note."""
    w = _words(lang)
    L = [f"# {w['ps_talk']}", "", f"**{w['ps_intent']}:** {p.get('hayal', '')}", "", f"## {w['ps_answers']}", ""]
    for q in p.get("sorular") or []:
        L.append(f"- **{q.get('soru', '')}** \u2192 {answer(q) or w['ps_no_answer']}")
    L += ["", f"## {w['ps_research']}", "", _research_md(p.get("research"), w), ""]
    return "\n".join(L)


def brief(p: dict[str, Any], limit: int = 1800) -> str:
    """The plan summary an agent card carries: intent, the answers, the steps, the research note (English labels,
    the person's words as they wrote them)."""
    d = data(p)
    L = [f"Intent: {d['intent'][:400]}"]
    L += [f"- {f.replace('_', ' ')}: {d[f]}" for f in ("feeling", "output", "audience", "done_when") if d[f]]
    soru = [q for q in p.get("sorular") or [] if q.get("cevap")]
    if soru:
        L.append("The person's answers:")
        L += [f"- {q.get('soru', '')} -> {answer(q)}" for q in soru]
    L.append("Steps: " + " | ".join(f"{n}. {s['name']}" for n, s in enumerate(d["steps"], 1)))
    if d.get("techniques"):
        L.append(
            "Techniques of this trade: " + "; ".join(f"{t.get('ad', '')} ({t.get('ne', '')})" for t in d["techniques"])
        )
    if d.get("bar"):
        L.append("The bar, the same whatever tools are used: " + "; ".join(d["bar"]))
    r = d.get("research") or {}
    if r.get("note"):
        L.append("Research note: " + str(r["note"])[:500])
        L += [f"- {x['title']} {x['link']}".strip() for x in r.get("sources") or []]
    return "\n".join(L)[:limit]


def write(folder: Path, p: dict[str, Any], lang: str = "tr") -> list[str]:
    """plan/PLAN.md, plan/plan-sayfasi.html and plan/konusma.md in the project folder (+ the .png when a headless
    browser is there, in the background). Returns the written paths relative to the folder."""
    d = data(p)
    yer = folder / "plan"
    yer.mkdir(parents=True, exist_ok=True)
    icerik = {
        "PLAN.md": markdown(d, lang),
        "plan-sayfasi.html": html_page(d, lang),
        "konusma.md": conversation(p, lang),
    }
    for ad, metin in icerik.items():
        (yer / ad).write_text(metin, encoding="utf-8", newline="")
    if PNG_IN_BACKGROUND:
        threading.Thread(target=_png, args=(yer / "plan-sayfasi.html",), daemon=True).start()
    return [f"plan/{ad}" for ad in FILES]


def _png(sayfa: Path) -> None:
    from pano_core import yapim  # noqa: PLC0415 - the desk's one headless browser path

    try:
        yapim.png_write(sayfa, sayfa.with_suffix(".png"))
    except Exception:  # noqa: BLE001, S110 - the picture is optional; the html is the sheet
        pass
