"""Work-flow canvas back end (WS-3): one canvas per project, kept next to the project's own steps.

What lives where (data folder, the same files the desk already writes):
- ``veri/projeler.json``      the project's steps stay the source of truth for text, owner and done state.
                              A canvas card that is a step writes back: title -> ``metin``, done -> ``yapildi``,
                              doer -> ``kim``; a new work card becomes a new step; "archive" sets ``durum: arsiv``.
- ``veri/tuval.json``         per project: stage, position, kind, cost, days, evidence, note, private flag, team,
                              budget cap, the board (Tahta) and the drawing (Cizim). Key ``ornek`` = sample flow.
- ``veri/bagimliliklar.json`` dependencies ``{id, kaynak, hedef, proje, tarih}`` (the WS-2 collection);
                              a removed link is archived (``arsiv: true``), never deleted.

Rules kept here once: a link that makes a loop is refused (also when the browser is bypassed); only a person
saves, assigns or applies (a request with an agent token gets 403); a private card never goes to a cloud model;
no call that costs money is made from this copy (cloud assistant answers "off", nothing is sent).
User-facing strings are ASCII escapes (repo rule: Python source is ASCII; product text is Turkish).
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import unicodedata
import urllib.request
from typing import Any
from urllib.parse import parse_qs, urlparse

from pano_core import ajanlar, cizim_anla, gecmis
from pano_core.kart import bag_kilidi_ac, baglanti_adi, kontrol_bekliyor

STAGES = 6  # default columns; a project may set its own (body "sutunlar", template or "Sutunlari duzenle")
MAX_STAGES = 12
FREE_KEYS = ("ornek", "taslak")  # canvases without a project: the sample flow and the Taslak (#298)
KEY_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
NODE_FIELDS = (
    "id adim asama asama_kaynak ox oy tur baslik yapan durum maliyet harcanan tavan gun bec kanit not gizli kay "
    "uyg model kare adim_yazi olcut yazan kart plan_gun gelen_id secim cevap sahip sabit malzeme"
).split()
PART_KEYS = ("tahta", "cizim", "cizim_dosya")  # cizim_dosya: the drawing's pictures (Excalidraw files)
MAX_BODY_NODES = 600
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1", "[::1]")
VENDOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web", "vendor")
VENDOR_PKGS = ("excalidraw", "three")  # hata avi #26: everything the pages load comes from here
VENDOR_TYPES = {".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8"}
RASTER = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/gif": ".gif"}

# product texts as u-escapes in raw strings: the Python source stays ASCII and the formatter keeps them as written
_RAW = {
    "loop": r"Ba\u011flanmad\u0131: bu ba\u011flant\u0131 d\u00f6ng\u00fc olu\u015fturur.",
    "agent": r"Bu karar\u0131 yaln\u0131z ki\u015fi verir: ajan \u00f6nerir, ki\u015fi uygular.",
    "stale": r"Tuval ba\u015fka bir yerde de\u011fi\u015fti; son hali y\u00fcklendi.",
    "no_project": r"B\u00f6yle bir proje yok.",
    "bad": r"Ge\u00e7ersiz istek.",
    "private": r"Gizli i\u015f bulut modele g\u00f6nderilmez. Hi\u00e7bir \u015fey g\u00f6nderilmedi.",
    "cloud_off": r"Bulut asistan\u0131 bu kopyada kapal\u0131: \u00fccret olu\u015fmad\u0131, hi\u00e7bir \u015fey g\u00f6nderilmedi.",  # noqa: E501
    "mcp_sent": r"\u0130stek ajan\u0131n gelen kutusuna b\u0131rak\u0131ld\u0131. Ajan\u0131n \u00f6nerisi gelince tuvalde hayalet olarak g\u00f6r\u00fcn\u00fcr; uygulamak senin elinde.",  # noqa: E501
    "local_down": r"Yerel modele ula\u015f\u0131lamad\u0131 (bu bilgisayarda \u00e7al\u0131\u015fm\u0131yor).",
    "key_local": r"Bu kopya d\u0131\u015far\u0131 ba\u011flanmaz: anahtar sunucuya gitmedi, kaydedilmedi.",
    "local_ok": r"Ba\u011flant\u0131 \u00e7al\u0131\u015f\u0131yor \u00b7 {n} model bulundu",
    "mcp_how": r"Ajan\u0131n MCP ile ba\u011flan\u0131r: bu bilgisayarda \201cellipix connect\u201d. Anahtar yok, cihaz onay\u0131 var.",  # noqa: E501
    "r_sen": r"Sen \u00b7 y\u00f6netici",
    "r_yard": r"Yard\u0131mc\u0131 ajan",
    "ask_how": r"canvas_propose(ops) ile \u00f6ner; uygulamak ki\u015finin i\u015fi.",
    "key_off": r"Anahtarl\u0131 model bu kopyada \u00e7a\u011fr\u0131lmaz (d\u0131\u015far\u0131 ba\u011flant\u0131 kapal\u0131): hi\u00e7bir \u015fey g\u00f6nderilmedi, \u00fccret yok.",  # noqa: E501
    "inbox": r"gelen kutusundan okur",
    "cizim": r"\u00c7izim",
    "ask": r"Tuval asistan\u0131 iste\u011fi",
    "fix": r"Tuval \u00f6nerine d\u00fczeltme",
    "show_fix": r"Tuvalde g\u00f6stererek d\u00fczeltme",
    "fix_sent": r"D\u00fczeltme ajana geri gitti. Yeni \u00f6nerisi gelince tuvalde hayalet olarak g\u00f6r\u00fcn\u00fcr.",  # noqa: E501
    "no_options": r"Model se\u00e7enek vermedi; bir daha dene ya da iste\u011fini a\u00e7.",
}
# what the person called the assistant for (#329: only when called); it goes to the agent, so plain English
KIP_HOW = {
    "parlat": "Polish this plan without changing what the person meant: clearer titles, a missing step, a better "
    'order, the right doer. Every change is a proposal the person applies or drops. Rename: {"op":"rename","id":..,'
    '"title":..}.',
    "secenek": "Give 2-3 really different ways to do this, each with what it gains (plus), what it costs (minus) and "
    "what could make it better: canvas_propose(options=[{title, plus, minus, better, ops}]).",
}
OPTION_KEYS = ("title", "plus", "minus", "better", "ops")
MSG = {k: v.encode("ascii").decode("unicode_escape") for k, v in _RAW.items()}


class Refuse(Exception):
    def __init__(self, code: int, msg: str) -> None:
        super().__init__(msg)
        self.code = code


# ---------------------------------------------------------------- small helpers


def _step_id(pid: str, node_id: str) -> str:
    """The step a canvas card gets on its first save; the same card always gets the same one."""
    return "a" + hashlib.sha256(f"{pid}:{node_id}".encode()).hexdigest()[:12]


def _key(v: Any) -> str:
    s = str(v or "")
    if not KEY_RE.match(s):
        raise Refuse(400, MSG["bad"])
    return s


def _is_agent(headers: Any) -> bool:
    """A request that carries an agent token is an agent: it may propose, never decide (V-6.2, red line)."""
    auth = str((headers.get("Authorization") if headers else "") or "")
    return auth.lower().startswith("bearer ") or bool(headers and headers.get("X-Rota-Agent"))


def _human(headers: Any) -> None:
    if _is_agent(headers):
        raise Refuse(403, MSG["agent"])


def _canvases(io: Any) -> dict[str, Any]:
    d = io.read_json(io.vpath("tuval"), {})
    return d if isinstance(d, dict) else {}


def _deps(io: Any) -> list[dict[str, Any]]:
    d = io.read_json(io.vpath("bagimliliklar"), [])
    return d if isinstance(d, list) else []


def _project(io: Any, pid: str) -> dict[str, Any] | None:
    return next((p for p in io.read_json(io.vpath("projeler"), []) if p.get("id") == pid), None)


def loops(edges: list[list[str]]) -> bool:
    """True when the directed graph has a cycle (Kahn)."""
    deg: dict[str, int] = {}
    out: dict[str, list[str]] = {}
    for a, b in edges:
        deg.setdefault(a, 0)
        deg[b] = deg.get(b, 0) + 1
        out.setdefault(a, []).append(b)
    q = [n for n, d in deg.items() if d == 0]
    seen = 0
    while q:
        n = q.pop()
        seen += 1
        for m in out.get(n, []):
            deg[m] -= 1
            if deg[m] == 0:
                q.append(m)
    return seen != len(deg)


def _lane_guess(project: dict[str, Any], i: int, n: int, done: bool) -> int:
    """First placement only (saved at once, marked asama_kaynak=tahmin until the person moves the card).
    The project's own stage (1-10) gives the lane of open steps; finished steps spread over the lanes before it."""
    lane = {1: 0, 2: 0, 3: 1, 4: 2, 5: 3, 6: 3, 7: 4, 8: 4, 9: 5, 10: 5}.get(int(project.get("asama") or 1), 0)
    if not done:
        return lane
    return min(lane, int(i * (lane + 1) / max(1, n))) if lane else 0


_FOLD = str.maketrans("\u0131\u0130\u015f\u015e\u011f\u011e\u00fc\u00dc\u00f6\u00d6\u00e7\u00c7", "iissgguuoocc")
DEFAULT_COLS = ("arastirma", "firsat", "plan", "isler", "teslim", "ders")  # the canvas page's default columns, folded
# a plan step's column (owner 28 Oct, Nosferatu: "everything sits in Research"): pack stage keys and the
# templates' stage names (plan_sablonlari.json, folded) -> Research 0, Plan 2, Work 3, Delivery 4, Lessons 5
STEP_LANE = {
    "niyet": 0, "arastirma": 0, "netlestir": 0, "arastir": 0, "hayal ve brif": 0, "kapsam": 0,
    "plan": 2, "kok": 2, "senaryo ve kurgu karti": 2, "tasarim": 2,
    "kartlar": 3, "uretim": 3, "yap": 3, "gorsel (once kare)": 3, "video uretimi": 3, "ses ve muzik": 3, "kod": 3,
    "kontrol": 4, "teslim": 4, "kurgu ve teslim": 4, "test": 4, "yayin hazirligi": 4,
    "olcum": 5,
}  # fmt: skip


def _fold(s: str) -> str:
    return str(s or "").translate(_FOLD).lower().strip()


def card_lane(k: dict[str, Any]) -> int | None:
    """The default-column lane of a work-engine card from its plan step: the pack stage key, else the template stage
    name its title starts with ("Netlestir: ..."), a "did it work?" card -> Lessons; None when it cannot tell."""
    if k.get("olcum"):
        return 5
    for key in (k.get("asama"), str(k.get("baslik") or "").split(":", 1)[0] if ":" in str(k.get("baslik")) else ""):
        lane = STEP_LANE.get(_fold(key))
        if lane is not None:
            return lane
    return 3 if k.get("plan_id") else None  # a plan's step with an unknown stage is work, never Research (PROG-13)


# ---------------------------------------------------------------- read
def _bagli_ajan(io: Any) -> str:
    """Who a card nobody was assigned shows before it starts: the connected agent, by its own name; the generic
    assistant
    with none. The card's atanan stays empty on purpose: it means any connected agent may take it.
    shortcut: the first healthy connection, not dispatch's own pick, upgrade when several agents answer the same
    desk."""
    B = io.read_json(io.vpath("baglantilar"), {})
    for b in B.get("baglantilar") or [] if isinstance(B, dict) else []:
        if b.get("bolum") == "ajan" and not b.get("arsiv") and (b.get("saglik") or {}).get("durum") != "kirmizi":
            if baglanti_adi(b.get("id")):
                return str(b["id"])
    return "claude"


def team(io: Any) -> list[dict[str, Any]]:
    """The person plus the agents the workspace knows (settings + Settings > Agents)."""
    st = io.settings() if hasattr(io, "settings") else {}
    aj = st.get("ajan") or {}
    raw = io.read_json(io.vpath("ayarlar_v2"), {}) if hasattr(io, "vpath") else {}
    prof = (raw or {}).get("profil") if isinstance(raw, dict) else None
    me = str((prof if isinstance(prof, dict) else {}).get("ad") or "").strip()[:40]
    # the person is the owner of every card (owner feedback 22 Oct): their profile name, never an agent's
    out = [{"id": "sen", "ad": me or "Sen", "tur": "insan", "rol": MSG["r_sen"], "bec": ["karar", "test"]}]
    out.append(
        {
            "id": "claude",
            "ad": str(aj.get("ad") or "Asistan")[:24],
            "tur": "ajan",
            "rol": "Ana ajan",
            "bec": ["arastirma", "yazi", "plan", "ders"],
        }
    )
    for a in io.read_json(io.vpath("ajanlar"), []) if os.path.exists(io.vpath("ajanlar")) else []:
        if isinstance(a, dict) and a.get("id") and not a.get("arsiv"):
            out.append(
                {
                    "id": str(a["id"])[:40],
                    "ad": str(a.get("ad") or a["id"])[:24],
                    "tur": "ajan",
                    "rol": str(a.get("rol") or MSG["r_yard"])[:40],
                    "bec": [str(a.get("rol") or "")],
                }
            )
    return out


def _report_head(io: Any, name: str) -> str:
    path = io.dpath("raporlar", os.path.basename(name))
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read(1600)
    except OSError:
        return ""


def sources(io: Any, p: dict[str, Any]) -> dict[str, Any]:
    """The project area: its reports (with the first lines), knowledge items, notes, decisions and the Radar finds
    that point at it. Keys are stable so a card can link to them: r:<report> d:<item> n:<i> k:<card> rd:<find>."""
    out: dict[str, Any] = {}
    for r in p.get("raporlar") or []:
        name = str(r if isinstance(r, str) else (r or {}).get("ad", ""))
        if name:
            head = _report_head(io, name)
            title = next((ln.lstrip("# ").strip() for ln in head.splitlines() if ln.startswith("#")), name)
            out["r:" + name] = {
                "tur": "Rapor",
                "ad": title[:120],
                "ozet": head,
                "url": "/api/rapor?ad=" + name,
                "rapor": name,
            }
    depo = {str(d.get("ad")): d for d in io.read_json(io.vpath("depo"), []) if isinstance(d, dict)}
    for d in p.get("depo") or []:
        name = str(d if isinstance(d, str) else (d or {}).get("baslik", "") or (d or {}).get("id", ""))
        if name:
            rec = depo.get(name) or {}
            out["d:" + name] = {
                "tur": "Bilgi",
                "ad": name,
                "ozet": str(rec.get("ne_icin") or "")[:400],
                "link": rec.get("link") or "",
            }
    for i, n in enumerate(p.get("notlar") or []):
        txt = str((n or {}).get("metin", ""))
        if txt:
            out[f"n:{i}"] = {"tur": "Not", "ad": txt[:60], "ozet": txt[:400]}
    for c in io.read_json(io.vpath("onaylar_v2"), []):
        if isinstance(c, dict) and c.get("proje") == p.get("id") and not c.get("test"):
            out["k:" + str(c.get("id"))] = {
                "tur": "Karar",
                "ad": str(c.get("baslik", ""))[:120],
                "ozet": str(c.get("neden", ""))[:400],
            }
    folder = io.dpath("bilgi", "dersler")  # the latest lessons of earlier work travel to the next one (48 h rule)
    names_l = (
        sorted((f for f in os.listdir(folder) if f.endswith(".md")), reverse=True)[:3] if os.path.isdir(folder) else []
    )
    for f in names_l:
        try:
            with open(os.path.join(folder, f), encoding="utf-8", errors="replace") as fh:
                head = fh.read(800)
        except OSError:
            continue
        title = next((ln.lstrip("# ").strip() for ln in head.splitlines() if ln.startswith("#")), f)
        out["ds:" + f] = {"tur": "Ders", "ad": title[:120], "ozet": head}
    calc = io.read_json(io.dpath("hesap.json"), {})
    names = {str((d or {}).get("ad", "")) for d in p.get("depo") or [] if isinstance(d, dict)} | {
        str(d) for d in p.get("depo") or [] if isinstance(d, str)
    }
    for f in ((calc.get("radar_onemli") or {}).get("liste") or [])[:200]:
        if isinstance(f, dict) and ((f.get("bizde") or {}).get("ad") in names or f.get("proje") == p.get("id")):
            out["rd:" + str(f.get("id"))] = {
                "tur": "Radar bulgusu",
                "ad": str(f.get("baslik", ""))[:120],
                "ozet": str(f.get("neden", ""))[:400],
                "link": str(f.get("url") or ""),
            }
    return out


STEP_SOURCE = {"rapor": "r", "radar": "rd", "depo": "d", "karar": "k"}


def _step_sources(a: dict[str, Any]) -> list[str]:
    """A step that came from somewhere (Radar "plana ekle", a report, a decision) names it: kaynak "radar:<id>"."""
    refs = a.get("kaynaklar") if isinstance(a.get("kaynaklar"), list) else [a.get("kaynak")]
    out = []
    for r in refs:
        kind, _, ident = str(r or "").partition(":")
        if kind in STEP_SOURCE and ident:
            out.append(f"{STEP_SOURCE[kind]}:{ident}")
    return out


def _versions(io: Any) -> dict[str, int]:
    """Store versions of what the canvas reads (the desk's version lock wants them back with every write)."""
    try:
        store = io.STORE
    except (AttributeError, KeyError):
        return {}  # a server without the store (no version lock)
    out: dict[str, int] = {}
    for name in ("projeler", "tuval", "bagimliliklar"):
        try:
            out[name] = int(store.oku(name)[1])
        except (OSError, ValueError, TypeError):
            continue
    return out


CARD_STATE = {
    "taslak": "sirada",
    "hazir": "sirada",
    "kilitli": "sirada",
    "calisiyor": "calisiyor",
    "takildi": "sirada",
    "kabul_bekliyor": "bekliyor",
    "review_pending": "bekliyor",
    "bitti": "bitti",
}


def delivered_frame(k: dict[str, Any]) -> str | None:
    """The frame a delivered card shows on the canvas: the image itself, a page's desktop shot, or a film's middle
    frame."""
    for c in (k.get("teslim") or {}).get("kontrol") or []:
        dosya = str(c.get("dosya") or "")
        if re.search(r"\.(png|jpe?g|webp)$", dosya, re.I):
            return dosya
        kare = [str(v) for v in c.get("kanitlar") or [] if str(v).lower().endswith(".png")]
        if kare:
            return next((v for v in kare if v.endswith("masaustu.png")), kare[len(kare) // 2])
    return None


def delivered_film(k: dict[str, Any]) -> str | None:
    """The film a delivered card can play on the canvas (the new look's thumbnail); a read, like delivered_frame."""
    for c in (k.get("teslim") or {}).get("kontrol") or []:
        dosya = str(c.get("dosya") or "")
        if re.search(r"\.(mp4|webm|mov)$", dosya, re.I):
            return dosya
    return None


def _card_nodes(io: Any, p: dict[str, Any], saved: dict[str, Any], default_cols: bool = False) -> list[dict[str, Any]]:
    """The work engine's cards of this project (WS-2 ``kartlar``) are canvas cards too. Their title, doer and state
    belong to the engine (claim, steps, evidence, acceptance); the canvas keeps where they stand and their links."""
    path = io.vpath("kartlar")
    if not os.path.exists(path):
        return []
    out = []
    ajan = _bagli_ajan(io)
    for k in io.read_json(path, []):
        if (
            not isinstance(k, dict)
            or (k.get("proje") or "") != p.get("id")
            or k.get("durum") in ("arsiv", None)
            or not k.get("id")
        ):
            continue
        n = dict(saved.get(k["id"]) or {})
        state_ = CARD_STATE.get(str(k.get("durum")), "sirada")
        # the agent said done but no file came: the person reads the open criteria, not their ids
        kt = k.get("kanitsiz_teslim") if state_ == "sirada" else None  # a later delivery answers it
        kanitsiz = None
        if isinstance(kt, dict):
            kanitsiz = [
                str(o.get("metin") or o["id"])[:120]
                for o in k.get("olcutler") or []
                if isinstance(o, dict) and o.get("id") in (kt.get("eksik") or [])
            ] or [str(kt.get("ozet") or "")[:120]]
        n.update(
            id=str(k["id"]),
            kart=True,
            baslik=str(k.get("baslik", ""))[:300],
            # "Ata > Claude Code": the card names that connection, not the generic assistant
            yapan={"sahip": "sen", "ajan": k.get("atanan") or ajan}.get(str(k.get("kim"))),
            durum=state_,
            kanit=state_ == "bitti" or bool(n.get("kanit")),
            maliyet=float((k.get("tahmin") or {}).get("tl", 0) or 0),
            kart_durum=k.get("durum"),
            kart_kare=delivered_frame(k),
            kart_film=delivered_film(k),
            # a delivery's next move, for the rail: the separate check still open, or the person's decision
            kart_bekler=("kontrol" if kontrol_bekliyor(k.get("teslim") or {}) else "karar")
            if state_ == "bekliyor"
            else None,
            kanitsiz=kanitsiz,
            # What to do: the person's own note wins; else the plan's sentence, which the card agent reads too
            **{"not": n.get("not") or str(k.get("ne") or "")[:1000]},
            # the run could not go on (quota, a restart...): the card says it in one sentence, the job is not lost
            bag_uyari=k.get("bag_uyari"),  # a card it builds on was sent back: said on the card, nothing deleted
            ajan_bekliyor=k.get("ajan_bekliyor")
            if state_ == "sirada" or (k.get("ajan_bekliyor") or {}).get("kod") == "izin"
            else None,
            olcut="; ".join(str(o.get("metin", "")) for o in (k.get("olcutler") or []) if isinstance(o, dict))[:600],
        )
        n.setdefault("tur", "is")
        n.setdefault("gun", 0.5)
        n.setdefault("bec", "")
        lane = card_lane(k) if default_cols else None
        if "asama" not in n:
            n["asama"], n["asama_kaynak"] = (
                (lane, "plan") if lane is not None else (_lane_guess(p, 0, 1, state_ == "bitti"), "tahmin")
            )
        elif lane is not None and n.get("asama_kaynak") == "tahmin" and n.get("asama") != lane:
            # once, for cards placed by the old guess: the person never moved it, so it goes to its step's column;
            # the browser finds it a free spot there (no ox/oy), the next save stores it as "plan"
            n.update(asama=lane, asama_kaynak="plan")
            n.pop("ox", None)
            n.pop("oy", None)
        out.append(n)
    return out


def state(io: Any, pid: str) -> dict[str, Any]:
    """GET /api/v2/tuval/durum: the canvas as the browser draws it (steps + saved layer + links)."""
    pid = _key(pid)
    layer = _canvases(io).get(pid) or {}
    edges = [
        [d["kaynak"], d["hedef"]] for d in _deps(io) if d.get("proje") == pid and not d.get("arsiv") and d.get("kaynak")
    ]
    if pid in FREE_KEYS:
        body = layer.get("durum")
        if pid == "taslak":  # the Taslak works with the real team (the person + the agents), never the sample's
            body = dict(body or {"dugumler": [], "kenarlar": []})
            body["ekip"], body["kaynak"] = team(io), body.get("kaynak") or {}
            # every card with no project lands here, an agent's draft too: the person sees all work on their desk
            kept = [n for n in body.get("dugumler") or [] if isinstance(n, dict) and "id" in n]
            cards = _card_nodes(io, {"id": ""}, {n["id"]: n for n in kept})
            body["dugumler"] = [n for n in kept if not n.get("kart")] + cards
        return {
            "_surumler": _versions(io),
            "proje": {"id": pid, "ad": ""},
            "surum": layer.get("surum", 0),
            "durum": body,
            "tahta": layer.get("tahta"),
            "cizim": layer.get("cizim"),
            "cizim_dosya": layer.get("cizim_dosya") or {},
        }
    p = _project(io, pid)
    if p is None:
        raise Refuse(404, MSG["no_project"])
    saved = {n["id"]: n for n in (layer.get("durum") or {}).get("dugumler", []) if isinstance(n, dict) and "id" in n}
    steps = [a for a in p.get("adimlar") or [] if a.get("durum") not in ("arsiv", "atlandi")]
    nodes: list[dict[str, Any]] = []
    by_step = {n["adim"]: n for n in saved.values() if n.get("adim")}  # a card made on the canvas keeps its id
    for i, a in enumerate(steps):
        n = dict(by_step.get(a["id"]) or saved.get(a["id"]) or {})
        karar = bool(a.get("secenekler")) or str(a.get("metin", "")).lstrip().upper().startswith("KARAR")
        n.update(id=n.get("id") or a["id"], adim=a["id"], baslik=str(a.get("metin", ""))[:300])
        n["bitis"] = a.get("tarih") or a.get("zaman") or None
        n.setdefault("tur", "karar" if karar else "is")
        kim = a.get("kim") or ""
        n["yapan"] = "sen" if kim == "sen" else (kim or n.get("yapan"))
        if a.get("yapildi"):
            n["durum"], n["kanit"] = "bitti", True
        elif n.get("durum") in (None, "bitti"):
            n["durum"] = "bekliyor" if karar and not a.get("cevap") else "sirada"
        if "asama" not in n:
            n["asama"], n["asama_kaynak"] = _lane_guess(p, i, len(steps), bool(a.get("yapildi"))), "tahmin"
        if a.get("secenekler") and not a.get("cevap"):
            n["secenekler"] = list(a["secenekler"])[:6]
        n["kay"] = list(dict.fromkeys(list(n.get("kay") or []) + _step_sources(a)))
        n.setdefault("maliyet", 0)
        n.setdefault("gun", 0.5)
        n.setdefault("bec", "karar" if karar else "")
        nodes.append(n)
    step_ids = {a["id"] for a in p.get("adimlar") or []}
    cols = (layer.get("durum") or {}).get("sutunlar")
    default_cols = not cols or [_fold(c) for c in cols] == list(DEFAULT_COLS)  # own columns: lanes stay guessed
    nodes += _card_nodes(io, p, saved, default_cols)
    card_ids = {n["id"] for n in nodes if n.get("kart")}
    nodes += [
        n
        for nid, n in saved.items()
        if nid not in step_ids and nid not in card_ids and not n.get("adim") and not n.get("kart")
    ]  # notes, apps
    ids = {n["id"] for n in nodes}
    edges += [  # links the work engine made between its cards (no project field) when both ends are here
        [d["kaynak"], d["hedef"]]
        for d in _deps(io)
        if not d.get("proje") and not d.get("arsiv") and d.get("kaynak") in ids and d.get("hedef") in ids
    ]
    body = dict(layer.get("durum") or {})
    ekip = team(io)
    for bag in dict.fromkeys(str(n.get("yapan")) for n in nodes if n.get("kart") and baglanti_adi(n.get("yapan"))):
        if all(u["id"] != bag for u in ekip):  # a connected agent the person assigned work to, by its own name
            ekip.append({"id": bag, "ad": baglanti_adi(bag), "tur": "ajan", "rol": MSG["r_yard"], "bec": []})
    body.update(
        dugumler=nodes,
        kenarlar=[e for e in edges if e[0] in ids and e[1] in ids],
        ekip=ekip,
        kaynak=sources(io, p),
    )
    body.setdefault("gizlenen", [])
    body.setdefault("sayac", len(nodes) + 1)
    return {
        "_surumler": _versions(io),
        "proje": {
            "id": pid,
            "ad": p.get("ad", ""),
            "asama": p.get("asama"),
            "durum": p.get("durum"),
            "klasor": io.folder_key(pid) if hasattr(io, "folder_key") else "",  # files under projeler/<this>
        },
        "surum": layer.get("surum", 0),
        "durum": body,
        "tahta": layer.get("tahta"),
        "cizim": layer.get("cizim"),
        "cizim_dosya": layer.get("cizim_dosya") or {},
    }


# ---------------------------------------------------------------- warnings, budget, critical path (as on screen)
def warnings(st: dict[str, Any], viewer_perms: list[int] | None = None) -> dict[str, list[str]]:
    """Per card: Kimsesiz, Girdisiz, Bekliyor / Sirasi gelmedi, budget over cap, evidence waiting.
    Mirrors uyarilar() in web/bolumler/tuval.js; the contract test compares both on the sample."""
    nodes = {n["id"]: n for n in st.get("dugumler", [])}
    gelen: dict[str, list[str]] = {}
    for a, b in st.get("kenarlar", []):
        gelen.setdefault(b, []).append(a)
    out: dict[str, list[str]] = {}
    for n in nodes.values():
        u: list[str] = []
        if n.get("tur") == "not":
            out[n["id"]] = u
            continue
        g = gelen.get(n["id"], [])
        if n.get("tur") != "uygulama" and not n.get("yapan"):
            u.append("kimsesiz")
        if int(n.get("asama") or 0) > 0 and n.get("tur") != "uygulama" and not g:
            u.append("girdisiz")
        open_in = [x for x in g if nodes.get(x, {}).get("durum") != "bitti"]
        if open_in and n.get("durum") != "bitti":
            u.append("sirasi_gelmedi" if n.get("durum") == "calisiyor" else "bekliyor")
        if n.get("tur") == "butce" and float(n.get("maliyet") or 0) > float(n.get("tavan") or 0):
            u.append("butce")
        if n.get("durum") == "bitti" and not n.get("kanit") and n.get("tur") != "uygulama":
            u.append("kanit_bekleniyor")
        out[n["id"]] = u
    return out


def numbers(st: dict[str, Any]) -> dict[str, Any]:
    """Budget breath (spent / planned / cap) and the critical path to delivery, from the cards' own values."""
    nodes = {n["id"]: n for n in st.get("dugumler", [])}
    edges = [e for e in st.get("kenarlar", []) if e[0] in nodes and e[1] in nodes]
    plan = sum(float(n.get("maliyet") or 0) for n in nodes.values())
    spent = sum(
        float(n.get("harcanan") if n.get("harcanan") is not None else n.get("maliyet") or 0)
        for n in nodes.values()
        if n.get("durum") == "bitti"
    )
    gelen: dict[str, list[str]] = {}
    out: dict[str, list[str]] = {}
    deg = {i: 0 for i in nodes}
    for a, b in edges:
        gelen.setdefault(b, []).append(a)
        out.setdefault(a, []).append(b)
        deg[b] += 1
    q = [i for i in nodes if deg[i] == 0]
    order: list[str] = []
    while q:
        x = q.pop(0)
        order.append(x)
        for y in out.get(x, []):
            deg[y] -= 1
            if deg[y] == 0:
                q.append(y)
    ef: dict[str, float] = {}
    prev: dict[str, str | None] = {}
    for i in order:
        n = nodes[i]
        rest = 0.0 if n.get("durum") == "bitti" else float(n.get("gun") or 0)
        m, p = float(n.get("plan_gun") or 0), None  # a planned day is the earliest start
        for g in gelen.get(i, []):
            if ef[g] > m or (p is None and ef[g] >= m):
                m, p = ef[g], g
        ef[i], prev[i] = m + rest, p
    last = None
    for i in ef:
        if last is None or ef[i] > ef[last]:
            last = i
    path: list[str] = []
    x = last
    while x:
        path.append(x)
        x = prev.get(x)
    cap = st.get("tavan")
    return {
        "plan": round(plan, 2),
        "harcanan": round(spent, 2),
        "tavan": cap,
        "kritik_yol": path[::-1],
        "teslime_gun": ef[last] if last else 0,
    }


# ---------------------------------------------------------------- write
def _clean_node(n: dict[str, Any]) -> dict[str, Any]:
    out = {k: n[k] for k in NODE_FIELDS if k in n}
    if isinstance(n.get("_y"), dict):
        out["_y"] = {k: n["_y"].get(k) for k in ("baslik", "yapan", "durum") if k in n["_y"]}
    out["id"] = _key(n.get("id"))
    out["asama"] = max(0, min(MAX_STAGES - 1, int(n.get("asama") or 0)))
    for k in ("baslik", "not"):
        if k in out:
            out[k] = str(out[k])[:4000]
    return out


def _sync_steps(io: Any, pid: str, nodes: list[dict[str, Any]], archived: list[dict[str, Any]]) -> None:
    """The project's steps follow the canvas: text, doer, done state, new work, archive (never delete)."""
    data = io.read_for_write(io.vpath("projeler"))
    p = next((x for x in data if x.get("id") == pid), None)
    if p is None:
        raise Refuse(404, MSG["no_project"])
    steps = p.setdefault("adimlar", [])
    by = {a.get("id"): a for a in steps}
    changed = False
    for n in nodes:
        a = by.get(n.get("adim") or "")
        if a is None:
            if n.get("tur") in ("not", "uygulama") or n.get("adim") or n.get("kart"):
                continue
            sid = _step_id(pid, n["id"])  # stable: a retry adds nothing
            if sid not in by:
                a = {"id": sid, "metin": str(n.get("baslik", ""))[:500], "kim": _who(n), "yapildi": False}
                a.update(olusturma=io.now(), kaynak="tuval")
                steps.append(a)
                by[sid] = a
                changed = True
            n["adim"] = sid
            a = by[sid]
        # only what the person changed on the canvas goes to the step ("_y" = the values the canvas loaded), so a
        # step ticked or renamed elsewhere meanwhile is never put back by a stale canvas
        y = n.get("_y") if isinstance(n.get("_y"), dict) else {}
        moved = lambda f, n=n, y=y: f not in y or n.get(f) != y.get(f)  # noqa: E731
        new_text = str(n.get("baslik", ""))[:500]
        if a.get("durum") == "arsiv" and a.get("arsiv_kaynak") == "tuval":  # Ctrl+Z after Delete: the card is back
            for k in ("durum", "arsiv_tarih", "arsiv_kaynak"):
                a.pop(k, None)
            changed = True
        if new_text and moved("baslik") and a.get("metin") != new_text:
            a["metin"], changed = new_text, True
        if n.get("yapan") is not None and moved("yapan") and _who(n) != a.get("kim"):
            a["kim"], changed = _who(n), True
        done = n.get("durum") == "bitti"
        if moved("durum") and done != bool(a.get("yapildi")):
            a["yapildi"] = done
            a["tarih"] = io.now()[:10] if done else ""
            changed = True
        proof = n.get("kanit")
        proof = str(proof)[:2000] if isinstance(proof, str) and proof.strip() else ("tuval" if proof else None)
        if proof and a.get("kanit") != proof and not (proof == "tuval" and a.get("kanit")):
            a["kanit"], changed = proof, True
    for n in archived:
        a = by.get(n.get("adim") or "")
        if a is not None and a.get("durum") not in ("arsiv", "atlandi"):
            a["durum"], a["arsiv_tarih"], a["arsiv_kaynak"], changed = "arsiv", io.now(), "tuval", True
    if changed:
        io.write_json(io.vpath("projeler"), data)
        io.log_change("projeler", p, "tuval")


def _who(n: dict[str, Any]) -> str:
    y = str(n.get("yapan") or "")
    return "sen" if y in ("sen", "") else y


def _store_images(io: Any, board: dict[str, Any], pid: str) -> None:
    """Pasted pictures go to the data folder (veri/ekler), the board keeps a link; same picture = same file. A
    project kept on this computer only (#441) has them written here first, never into the synced folder."""
    here = io.attachment_dir(pid) if hasattr(io, "attachment_dir") else None
    for k in board.get("kartlar") or []:
        m = re.match(r"data:(image/[a-z]+);base64,(.+)$", str(k.get("src", "")), re.S)
        if not m or m.group(1) not in RASTER:
            continue
        raw = base64.b64decode(m.group(2))
        if len(raw) > 8 * 1024 * 1024:
            k["src"] = ""
            continue
        name = "tv-" + hashlib.sha256(raw).hexdigest()[:16] + RASTER[m.group(1)]
        path = os.path.join(here, name) if here else io.dpath("veri", "ekler", name)
        if not os.path.exists(path):
            if not here and not io.inside_data(path):
                raise PermissionError("write outside the data folder")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(raw)
        k["src"] = "/api/ek?ad=" + name


def save(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/kaydet {proje, surum, durum} or {proje, surum, parca: tahta|cizim, veri}."""
    _human(headers)
    pid = _key(req.get("proje"))
    all_c = _canvases(io)
    layer = dict(all_c.get(pid) or {})
    if req.get("surum") is not None and int(req["surum"]) != int(layer.get("surum", 0)):
        raise Refuse(409, MSG["stale"])
    part = req.get("parca")
    if part:
        if part not in PART_KEYS:
            raise Refuse(400, MSG["bad"])
        val = req.get("veri")
        if part == "tahta" and isinstance(val, dict):
            _store_images(io, val, pid)
        if part == "cizim_dosya":
            val = cizim_anla.dosyalar_yaz(io, pid, val, layer.get("cizim_dosya"), layer.get("cizim"))
        elif part == "cizim":
            layer["cizim_dosya"] = cizim_anla.dosya_buda(layer.get("cizim_dosya"), val)
        layer[part] = val
    else:
        st = req.get("durum")
        if not isinstance(st, dict) or not isinstance(st.get("dugumler"), list):
            raise Refuse(400, MSG["bad"])
        if len(st["dugumler"]) > MAX_BODY_NODES:
            raise Refuse(400, MSG["bad"])
        nodes = [_clean_node(n) for n in st["dugumler"] if isinstance(n, dict)]
        ids = {n["id"] for n in nodes}
        edges = [[str(a), str(b)] for a, b in st.get("kenarlar", []) if a in ids and b in ids and a != b]
        if loops(edges):
            raise Refuse(400, MSG["loop"])
        archived = [n for n in st.get("arsiv", []) if isinstance(n, dict)]
        fresh = [n for n in nodes if not n.get("adim")]
        if pid not in FREE_KEYS:
            # a step card the last save had and this one leaves out (Ctrl+Z of a new card) goes to the archive too
            # a card that lost its link (an undo restored a copy made before the save answered) keeps its stable step
            kept = {n.get("adim") or _step_id(pid, n["id"]) for n in nodes} | {n.get("adim") for n in archived}
            prev = (layer.get("durum") or {}).get("dugumler") or []
            gone = [n for n in prev if isinstance(n, dict) and n.get("adim") and n["adim"] not in kept]
            _sync_steps(io, pid, nodes, archived + gone)
            _sync_cards(
                io, pid, ids, {str(n.get("id")) for n in archived}, (layer.get("durum") or {}).get("arsiv") or []
            )
        new_steps = {n["id"]: n["adim"] for n in fresh if n.get("adim")}
        body = {
            k: st[k]
            for k in (
                "gizlenen",
                "gecT",
                "kurallar",
                "kuralYaz",
                "sayac",
                "lw",
                "projeNot",
                "tavan",
                "ekip",
                "kaynak",
                "sutunlar",
                "gruplar",
                "sablon",
                "ipuclari",
                "menu",
            )
            if k in st
        }
        if pid in FREE_KEYS:
            body["ekip"], body["kaynak"] = st.get("ekip"), st.get("kaynak")
        if isinstance(body.get("sutunlar"), list):
            body["sutunlar"] = [str(c)[:40] for c in body["sutunlar"] if str(c).strip()][:MAX_STAGES] or None
        body.update(
            dugumler=[{k: v for k, v in n.items() if k != "_y"} for n in nodes],
            arsiv=[_clean_node(n) for n in archived][-200:],
        )
        layer["durum"] = body
        _write_edges(io, pid, edges)
    layer["surum"] = int(layer.get("surum", 0)) + 1
    layer["guncelleme"] = io.now()
    all_c[pid] = layer
    io.write_json(io.vpath("tuval"), all_c)
    return {"ok": True, "surum": layer["surum"], "adimlar": locals().get("new_steps") or {}}


def _sync_cards(io: Any, pid: str, here: set[str], archived: set[str], before: list[Any]) -> None:
    """Delete on the canvas closes the person's work card (never deletes it); Ctrl+Z gives back its status. Only a card
    deleted in this save: one the person opened elsewhere later is not closed again by an old archive row. An accepted
    delivery stays delivered."""
    path = io.vpath("kartlar")
    if not os.path.exists(path):
        return
    cards = io.read_json(path, [])
    new = archived - here - {str(n.get("id")) for n in before if isinstance(n, dict)}
    changed = False
    for k in cards:
        if not isinstance(k, dict) or k.get("proje") != pid:
            continue
        if k.get("id") in new and k.get("durum") not in ("arsiv", "bitti"):
            k["arsiv_onceki"], k["durum"], k["arsiv_kaynak"], k["arsiv_tarih"] = (
                k.get("durum"),
                "arsiv",
                "tuval",
                io.now(),
            )
            k.pop("kira", None)
            k.pop("arsiv_ajan", None)
            changed = True
        elif k.get("id") in here and k.get("durum") == "arsiv" and k.get("arsiv_kaynak") == "tuval":
            k["durum"] = k.pop("arsiv_onceki", None) or "hazir"
            k.pop("arsiv_kaynak", None)
            k.pop("arsiv_tarih", None)
            changed = True
    if changed:
        io.write_json(path, cards)


def _write_edges(io: Any, pid: str, edges: list[list[str]]) -> None:
    deps = _deps(io)
    want = {(a, b) for a, b in edges}
    have = set()
    for d in deps:
        if d.get("proje") != pid or d.get("arsiv"):
            continue
        pair = (d.get("kaynak"), d.get("hedef"))
        if pair in want:
            have.add(pair)
        else:
            d["arsiv"], d["arsiv_tarih"] = True, io.now()  # removed link: archived, never deleted
    for a, b in sorted(want - have):
        did = "dep_" + hashlib.sha256(f"{pid}:{a}>{b}:{io.now()}".encode()).hexdigest()[:10]
        deps.append({"id": did, "kaynak": a, "hedef": b, "proje": pid, "tarih": io.now()})
    io.write_json(io.vpath("bagimliliklar"), deps)
    cards = io.read_json(io.vpath("kartlar"), [])
    if bag_kilidi_ac(cards, deps):  # the person removed the link that held a card: it opens
        io.write_json(io.vpath("kartlar"), cards)


def link(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/adim-bagla {proje, kaynak, hedef}: one dependency; a loop is refused here too."""
    pid = _key(req.get("proje"))
    a, b = _key(req.get("kaynak")), _key(req.get("hedef"))
    cur = [[d["kaynak"], d["hedef"]] for d in _deps(io) if d.get("proje") == pid and not d.get("arsiv")]
    if a == b or loops(cur + [[a, b]]):
        raise Refuse(400, MSG["loop"])
    if [a, b] not in cur:
        _write_edges(io, pid, cur + [[a, b]])
        _bump(io, pid)
    return {"ok": True}


def _layer_node(io: Any, pid: str, nid: str, fn: Any) -> dict[str, Any]:
    all_c = _canvases(io)
    layer = all_c.setdefault(pid, {})
    body = layer.setdefault("durum", {})
    nodes = body.setdefault("dugumler", [])
    n = next((x for x in nodes if x.get("id") == nid), None)
    if n is None:
        n = {"id": nid, "adim": nid if pid not in FREE_KEYS else None}
        nodes.append(n)
    fn(n)
    layer["surum"] = int(layer.get("surum", 0)) + 1
    io.write_json(io.vpath("tuval"), all_c)
    return {"ok": True, "surum": layer["surum"]}


def _bump(io: Any, pid: str) -> None:
    all_c = _canvases(io)
    layer = all_c.setdefault(pid, {})
    layer["surum"] = int(layer.get("surum", 0)) + 1
    io.write_json(io.vpath("tuval"), all_c)


def assign(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/ata {proje, id, yapan}: a person assigns; an agent may only propose."""
    _human(headers)
    pid, nid = _key(req.get("proje")), _key(req.get("id"))
    who = str(req.get("yapan") or "")[:40] or None
    out = _layer_node(io, pid, nid, lambda n: n.update(yapan=who))
    if pid not in FREE_KEYS:
        _sync_steps(io, pid, [{"id": nid, "adim": nid, "yapan": who, "baslik": ""}], [])
    return out


def place(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/konum {proje, id, asama, ox, oy}: stage and position (the person's move)."""
    pid, nid = _key(req.get("proje")), _key(req.get("id"))
    st = max(0, min(MAX_STAGES - 1, int(req.get("asama") or 0)))
    return _layer_node(
        io,
        pid,
        nid,
        lambda n: n.update(
            asama=st, asama_kaynak="kisi", ox=float(req.get("ox") or 24), oy=float(req.get("oy") or 104)
        ),
    )


def reset_sample(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/sifirla {proje: "ornek"}: the sample flow starts again; the old one is kept."""
    _human(headers)
    if req.get("proje") != "ornek":
        raise Refuse(400, MSG["bad"])
    all_c = _canvases(io)
    old = all_c.get("ornek") or {}
    keep = (old.get("onceki") or [])[-4:]
    if old.get("durum"):
        keep.append({k: v for k, v in old.items() if k != "onceki"})
    all_c["ornek"] = {"surum": int(old.get("surum", 0)) + 1, "onceki": keep}
    io.write_json(io.vpath("tuval"), all_c)
    _write_edges(io, "ornek", [])
    return {"ok": True, "surum": all_c["ornek"]["surum"]}


# ---------------------------------------------------------------- assistant: the chosen agent, privacy first
def agents(io: Any) -> list[dict[str, Any]]:
    """Picker rows: the main agent from settings (it reads the inbox over MCP), Settings > Agents records. Never a key.
    Nothing is invented: a workspace with no agent shows none (the screen says "no agent connected, connect one")."""
    rows: list[dict[str, Any]] = []
    main = (io.settings() if hasattr(io, "settings") else {}).get("ajan") or {}
    names = {
        "claude-code": "Claude Code",
        "codex": "Codex",
        "cursor": "Cursor",
        "gemini-cli": "Gemini CLI",
        "opencode": "OpenCode",
    }
    if main.get("tur") in names:
        rows.append(
            {
                "id": "sef",
                "ad": str(main.get("ad") or "Asistan")[:40],
                "alt": f"{names[main['tur']]} {chr(183)} {MSG['inbox']}",
                "grup": "bagli",
                "tip": "mcp",
                "uc": "",
                "yerel": False,
            }
        )
    store = getattr(io, "STORE", None)
    if store is not None:  # Tur 2b c.3: the one record and the one selector (an agent app chats in its own window)
        from pano_core import baglantilar  # noqa: PLC0415

        for k in baglantilar.kayitlar(store):
            ide = k.get("tur") == "ide"  # an agent app takes the work through its inbox (approved mock-up FT-029)
            if baglantilar.secilebilir(k, "ata" if ide else "asistan")[0]:
                loop = k.get("tur") == "yerel_model"  # answers on 127.0.0.1: called from here
                local = ajanlar.yerel_mi(k)  # the one privacy rule: its model runs on this computer
                rows.append(
                    {
                        "id": str(k["id"])[:40],
                        "ad": str(k.get("ad") or k.get("saglayici"))[:40],
                        "alt": str(k.get("model") or k.get("saglayici"))[:60],
                        "grup": "yerel" if local else "bagli",
                        "tip": "yerel" if loop else "mcp" if ide else "anahtar",
                        "uc": ajanlar.uc_oku(k) if loop else "",
                        "model": str(k.get("model") or "")[:80],
                        "yerel": local,
                    }
                )
        return rows
    for a in io.read_json(io.vpath("ajanlar"), []) if os.path.exists(io.vpath("ajanlar")) else []:
        if not isinstance(a, dict) or a.get("arsiv"):
            continue
        prov = str(a.get("saglayici") or "")
        loop = prov == "yerel" or (urlparse(ajanlar.uc_oku(a)).hostname or "") in LOCAL_HOSTS
        local = ajanlar.yerel_mi(a)  # the one privacy rule
        mcp = prov in ajanlar.AGENT_APPS
        rows.append(
            {
                "id": str(a.get("id"))[:40],
                "ad": str(a.get("ad") or prov)[:40],
                "alt": str(a.get("model") or prov)[:60],
                "grup": "yerel" if local else "bagli",
                "tip": "yerel" if loop and not mcp else "mcp" if mcp else "anahtar",
                "uc": ajanlar.uc_oku(a) if loop else "",
                "model": str(a.get("model") or "")[:80],
                "yerel": local,
            }
        )
    return rows


def _context(st: dict[str, Any], ids: list[str]) -> str:
    """What a model may read: card titles, stages, doers, links and notes; private cards are left out."""
    nodes = [n for n in st.get("dugumler", []) if not n.get("gizli")]
    keep = {n["id"] for n in nodes}
    lines = [
        f"{n['id']}|{n.get('asama')}|{n.get('tur')}|{n.get('yapan') or '-'}|{n.get('baslik', '')[:80]}" for n in nodes
    ]
    lines += [f"{a}>{b}" for a, b in st.get("kenarlar", []) if a in keep and b in keep]
    lines += [f"note {n['id']}: {str(n.get('not'))[:300]}" for n in nodes if n.get("not") and n["id"] in ids]
    return "\n".join(lines)[:12000]


def _card(io: Any) -> str:
    """The person card (#271 S4): the assistant reads how the person works, the same text the agent hook gives."""
    try:
        from pano_core import kisi_karti

        return kisi_karti.card_text(kisi_karti.memory_dir(io.CFG["data"]))
    except (ImportError, KeyError, AttributeError, TypeError):
        return ""


def _private_ok(io: Any, who: dict[str, Any]) -> bool:
    """A private card may go only to a model on this computer (ajanlar.yerel_mi). The screen's own "tip" is never
    trusted: the record decides; an address the screen sends must pass the same rule."""
    if str(who.get("tip") or "") != "yerel":
        return False
    row = next((r for r in agents(io) if r["id"] == str(who.get("id") or "")), None)
    sent = {"saglayici": "yerel", "uc": str(who.get("uc") or ""), "model": str(who.get("model") or "")}
    return (row is None or row["yerel"] is True) and ajanlar.yerel_mi(sent)


def ask(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/asistan {proje, asistan: {tip, id, uc}, metin, ids}.
    private card involved + not local -> refused before anything leaves; cloud -> off in this copy (no spend);
    MCP agent -> request in its inbox, its canvas_propose comes back as a ghost; local model -> one call on
    this computer, answer = JSON actions the screen validates and shows as a ghost (never applied here)."""
    pid = _key(req.get("proje"))
    who = req.get("asistan") or {}
    tip = str(who.get("tip") or "")
    st = (state(io, pid).get("durum") or {}) if pid != "ornek" else ((_canvases(io).get(pid) or {}).get("durum") or {})
    by = {n["id"]: n for n in st.get("dugumler", [])}
    ids = [str(i) for i in req.get("ids") or [] if isinstance(i, str)]
    private = [i for i in ids if (by.get(i) or {}).get("gizli") or i in (req.get("gizli") or [])]
    if private and not _private_ok(io, who):
        return {"ok": False, "engel": True, "gizli": private[0], "mesaj": MSG["private"], "gonderilen": 0}
    if tip == "bulut":
        return {"ok": False, "kapali": True, "mesaj": MSG["cloud_off"], "gonderilen": 0}
    if tip == "anahtar":
        return {"ok": False, "kapali": True, "mesaj": MSG["key_off"], "gonderilen": 0}
    text = str(req.get("metin") or "")[:2000]
    kip = str(req.get("kip") or "")
    card = _card(io)
    if tip == "mcp":
        msgs = io.read_for_write(io.vpath("mesajlar"))
        how = MSG["ask_how"] + (f"\n{KIP_HOW[kip]}" if kip in KIP_HOW else "")
        body = f"{MSG['ask']} - {pid}\n{text}\n---\n{_context(st, ids)}\n---\n{how}"
        if card:
            body += f"\n---\nPerson card:\n{card}"
        msgs.append(
            {
                "id": io.new_id("m"),
                "tarih": io.now(),
                "yazan": "sen",
                "metin": body[:10000],
                "ekler": [],
                "etiket": "tuval",
                "okundu": False,
                "yanitlar": [],
                "proje": pid,
                "hedef": str(who.get("id") or "")[:40],
            }
        )
        io.write_json(io.vpath("mesajlar"), msgs)
        return {"ok": True, "bekliyor": True, "mesaj": MSG["mcp_sent"], "gonderilen": 1}
    if tip == "yerel":
        uc = str(who.get("uc") or "")
        if (urlparse(uc).hostname or "") not in LOCAL_HOSTS:
            raise Refuse(400, MSG["bad"])
        acts = (
            '{"op":"add","title":..,"stage":0-5} | {"op":"link","from":id,"to":id} | '
            '{"op":"assign","id":..,"to":member} | {"op":"rename","id":..,"title":..} | '
            '{"op":"move","id":..,"stage":0-5} | {"op":"remove","id":..}'
        )
        answer = (
            'Answer ONLY a JSON object {"options":[{"title":..,"plus":..,"minus":..,"better":..,"ops":[actions]}]} '
            "with 2-3 really different options. Actions: " + acts + ". Max 8 per option."
            if kip == "secenek"
            else "Answer ONLY a JSON list of actions: " + acts + ". Max 8."
        )
        prompt = (
            "You edit a work-flow canvas. "
            + (KIP_HOW["parlat"] + " " if kip == "parlat" else "")
            + answer
            + "\nCanvas (id|stage|kind|doer|title):\n"
            + _context(st, ids)
            + "\nRequest: "
            + text
            + (f"\nHow this person works (person card):\n{card}" if card else "")
        )
        try:
            r = urllib.request.Request(  # noqa: S310 - loopback only (checked above)
                uc.rstrip("/") + "/chat/completions",
                json.dumps(
                    {"model": who.get("model") or "", "messages": [{"role": "user", "content": prompt}]}
                ).encode(),
                {"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(r, timeout=60) as resp:  # noqa: S310 - loopback only (checked above)
                ans = json.loads(resp.read().decode("utf-8"))
            content = ((ans.get("choices") or [{}])[0].get("message") or {}).get("content", "")
            if kip == "secenek":
                return _options_answer(content)
            m = re.search(r"\[.*\]", content, re.S)
            ops = json.loads(m.group(0)) if m else []
            return {"ok": True, "ops": [o for o in ops if isinstance(o, dict)][:8], "gonderilen": 1}
        except (OSError, ValueError):
            return {"ok": False, "ulasilamadi": True, "mesaj": MSG["local_down"], "gonderilen": 0}
    raise Refuse(400, MSG["bad"])


def _options_answer(content: str) -> dict[str, Any]:
    """A local model's 2-3 options (#328), shaped like canvas_propose options; the screen validates every action."""
    m = re.search(r"\{.*\}", content, re.S)
    try:
        raw = json.loads(m.group(0)).get("options") if m else None
    except (ValueError, AttributeError):
        raw = None
    opts = [
        {k: (o["ops"][:8] if k == "ops" else str(o.get(k) or "")[:300]) for k in OPTION_KEYS}
        for o in (raw if isinstance(raw, list) else [])[:3]
        if isinstance(o, dict) and isinstance(o.get("ops"), list) and o["ops"]
    ]
    if len(opts) < 2:
        return {"ok": False, "bos": True, "mesaj": MSG["no_options"], "gonderilen": 1}
    return {"ok": True, "secenekler": opts, "gonderilen": 1}


def proposals(io: Any, pid: str) -> dict[str, Any]:
    """GET /api/v2/tuval/oneriler?proje=: what a connected agent proposed with canvas_propose (WS-2 tuval_oneriler),
    still waiting and not expired. The screen shows it as a ghost; only a person applies it."""
    pid = _key(pid)
    now = io.now()
    out = []
    for r in io.read_json(io.vpath("tuval_oneriler"), []) if os.path.exists(io.vpath("tuval_oneriler")) else []:
        if not isinstance(r, dict) or r.get("durum") != "bekliyor" or str(r.get("bitis") or "9") < now:
            continue
        anchor = r.get("anchor")
        target = anchor.get("project_id") if isinstance(anchor, dict) else anchor
        if target == pid:
            out.append(
                {k: r.get(k) for k in ("id", "ops", "sonuc", "kimden", "bitis", "reason", "prova", "secenekler")}
            )
    return {"oneriler": out}


def close_proposal(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/oneri-kapat {id, durum: uygulandi|vazgecildi|duzelt, not}: the person's answer to an agent's
    proposal. Duzelt closes it and puts the person's note in the same agent's inbox; its next proposal answers it."""
    _human(headers)
    pid = _key(req.get("id"))
    verdict = req.get("durum")
    note = str(req.get("not") or "").strip()[:1000]
    if verdict not in ("uygulandi", "vazgecildi", "duzelt") or (verdict == "duzelt" and not note):
        raise Refuse(400, MSG["bad"])
    data = io.read_for_write(io.vpath("tuval_oneriler")) if os.path.exists(io.vpath("tuval_oneriler")) else []
    rec = next((r for r in data if isinstance(r, dict) and r.get("id") == pid), None)
    if rec is None or rec.get("durum") != "bekliyor":
        raise Refuse(409, MSG["stale"])
    if verdict == "duzelt":
        anchor = rec.get("anchor")
        proje = str((anchor.get("project_id") if isinstance(anchor, dict) else anchor) or "")
        ops = json.dumps(rec.get("ops") or [], ensure_ascii=False)[:3000]
        msgs = io.read_for_write(io.vpath("mesajlar")) if os.path.exists(io.vpath("mesajlar")) else []
        msgs.append(
            {
                "id": io.new_id("m"),
                "tarih": io.now(),
                "yazan": "sen",
                "metin": f"{MSG['fix']} - {proje}\n{note}\n---\nYour proposal {pid}: {ops}\n---\n{MSG['ask_how']}",
                "ekler": [],
                "etiket": "tuval",
                "okundu": False,
                "yanitlar": [],
                "proje": proje,
                "hedef": str(rec.get("kimden") or "")[:40],
            }
        )
        io.write_json(io.vpath("mesajlar"), msgs)
        rec["geri_bildirim"] = note
    rec.update(durum="duzeltildi" if verdict == "duzelt" else verdict, karar_tarih=io.now(), karar_veren="sen")
    io.write_json(io.vpath("tuval_oneriler"), data)
    return {"ok": True, "mesaj": MSG["fix_sent"]} if verdict == "duzelt" else {"ok": True}


def run_log(io: Any, pid: str, kart: str = "") -> dict[str, Any]:
    """GET /api/v2/tuval/gunluk?proje=[&kart=]: the project's change and status history, newest first (#413 item 7):
    the desk's change ledger (steps, notes, status, order), the work engine's events for its cards (the same ledger,
    and the live work log #108 for records the ledger does not hold), agent proposals, the requests the canvas sent,
    and what is half done now. Each row says what kind of change it is and who did it (pano_core/gecmis.py); the
    canvas log panel and the project page show it. ``kart`` keeps one card's rows."""
    pid = _key(pid)
    kart = _key(kart) if kart else ""
    rows: list[dict[str, Any]] = []
    cards_all = (
        [k for k in io.read_json(io.vpath("kartlar"), []) if isinstance(k, dict) and k.get("proje") == pid]
        if os.path.exists(io.vpath("kartlar"))
        else []
    )
    cards = {str(k.get("id")) for k in cards_all}
    seen: set[str] = set()
    led = io.dpath("veri", "degisiklikler.jsonl")
    if os.path.isfile(led):
        with open(led, encoding="utf-8", errors="replace") as f:
            for line in f.readlines()[-4000:]:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(r, dict):
                    continue
                if r.get("id") == pid and "zaman" in r:
                    rows.append(gecmis.satir(r, "defter"))
                elif r.get("ref") in cards or (r.get("ref") == pid and "tarih" in r):
                    seen.add(str(r.get("id")))
                    rows.append(gecmis.satir(r, "is"))
    if cards and os.path.exists(io.vpath("calisma_gunlugu")):
        for e in io.read_json(io.vpath("calisma_gunlugu"), []):
            if isinstance(e, dict) and e.get("ref") in cards and str(e.get("id")) not in seen:
                rows.append(gecmis.satir(e, "is"))
    if os.path.exists(io.vpath("tuval_oneriler")):
        for r in io.read_json(io.vpath("tuval_oneriler"), []):
            anchor = r.get("anchor") if isinstance(r, dict) else None
            if isinstance(r, dict) and (
                anchor == pid or (isinstance(anchor, dict) and anchor.get("project_id") == pid)
            ):
                rows.append(
                    gecmis.satir(
                        {
                            "zaman": r.get("karar_tarih") or r.get("bitis"),
                            "kim": "ajan:" + str(r.get("kimden") or ""),
                            "ne": "canvas_propose " + str(r.get("durum")),
                            "yeni": r.get("reason") or "",
                        },
                        "oneri",
                    )
                )
    for m in io.read_json(io.vpath("mesajlar"), []):
        if isinstance(m, dict) and m.get("etiket") == "tuval" and m.get("proje") == pid:
            lines = str(m.get("metin", "")).split("\n")
            rows.append(
                gecmis.satir(
                    {
                        "zaman": m.get("tarih"),
                        "kim": "sen",
                        "ne": MSG["ask"],
                        "yeni": lines[1][:120] if len(lines) > 1 else "",
                    },
                    "istek",
                )
            )
    p = next((x for x in io.read_json(io.vpath("projeler"), []) if isinstance(x, dict) and x.get("id") == pid), None)
    rows += gecmis.yarim(p, cards_all, io.now())
    if kart:
        rows = [r for r in rows if r.get("ref") == kart]
    rows = [r for r in rows if r.get("zaman")][::-1]  # within one second the later record comes first
    rows.sort(key=lambda r: str(r["zaman"]), reverse=True)
    return {"gunluk": rows[:200]}


def read_handwriting(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/el-yazisi {asistan: {uc, model}, gorsel: data:image/png}: handwriting layer 2. The picture of
    the strokes goes to a model on this computer only (loopback address); its reading comes back as text."""
    who = req.get("asistan") or {}
    uc = str(who.get("uc") or "")
    if (urlparse(uc).hostname or "") not in LOCAL_HOSTS:
        return {"ok": False, "mesaj": MSG["private"], "gonderilen": 0}
    img = str(req.get("gorsel") or "")
    if not img.startswith("data:image/png;base64,") or len(img) > 6 * 1024 * 1024:
        raise Refuse(400, MSG["bad"])
    msg = {
        "role": "user",
        "content": [
            {
                "type": "text",
                "text": "Read the handwriting in this picture. Answer only the text, in its own language.",
            },
            {"type": "image_url", "image_url": {"url": img}},
        ],
    }
    try:
        r = urllib.request.Request(  # noqa: S310 - loopback only (checked above)
            uc.rstrip("/") + "/chat/completions",
            json.dumps({"model": who.get("model") or "", "messages": [msg]}).encode(),
            {"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(r, timeout=90) as resp:  # noqa: S310 - loopback only
            ans = json.loads(resp.read().decode("utf-8"))
        text = str(((ans.get("choices") or [{}])[0].get("message") or {}).get("content", "")).strip()[:500]
        return {"ok": bool(text), "metin": text, "gonderilen": 1, "mesaj": "" if text else MSG["local_down"]}
    except (OSError, ValueError):
        return {"ok": False, "mesaj": MSG["local_down"], "gonderilen": 0}


def agent_test(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/ajan-test {tip, uc}: a local address is really probed; a key never reaches the server."""
    tip = str(req.get("tip") or "")
    if tip == "uc":
        uc = str(req.get("uc") or "")
        if (urlparse(uc).hostname or "") not in LOCAL_HOSTS:
            return {"ok": False, "mesaj": MSG["key_local"]}
        try:
            with urllib.request.urlopen(uc.rstrip("/") + "/models", timeout=3) as resp:  # noqa: S310 - loopback
                n = len((json.loads(resp.read().decode("utf-8")) or {}).get("data") or [])
            return {"ok": True, "mesaj": MSG["local_ok"].format(n=n)}
        except (OSError, ValueError):
            return {"ok": False, "mesaj": MSG["local_down"]}
    if tip == "mcp":
        return {"ok": True, "mesaj": MSG["mcp_how"]}
    return {"ok": True, "mesaj": MSG["key_local"]}


def agent_add(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/ajan {ad, saglayici, rol, uc}: the Settings > Agents record, without any key."""
    _human(headers)
    data = io.read_for_write(io.vpath("ajanlar")) if os.path.exists(io.vpath("ajanlar")) else []
    prov = str(req.get("saglayici") or "")[:30]
    uc = str(req.get("uc") or "")[:200]
    if uc and (urlparse(uc).hostname or "") not in LOCAL_HOSTS:
        uc = ""
    rec = {
        "id": "ajn_" + hashlib.sha256(f"{prov}:{req.get('ad')}:{io.now()}".encode()).hexdigest()[:8],
        "ad": str(req.get("ad") or prov)[:40],
        "saglayici": "yerel" if uc else prov,
        "rol": str(req.get("rol") or "")[:40],
        "uc_var": bool(uc),
        "anahtar_var": False,
        "tarih": io.now(),
    }
    if uc:  # #402: the address goes to the OS keychain, never into ajanlar.json
        try:
            ajanlar.anahtarlik().set_password(ajanlar.SERVICE, f"{rec['id']}:uc", uc)
        except ajanlar.AnahtarlikYok:
            raise Refuse(400, MSG["bad"]) from None
    data.append(rec)
    io.write_json(io.vpath("ajanlar"), data)
    return {"ok": True, "ajan": {**rec, "uc": uc}}


def _fold(t: str) -> str:
    t = str(t or "").replace("I", "i").replace(chr(304), "i").lower().replace(chr(305), "i")
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))


def search(io: Any, q: str) -> dict[str, Any]:
    """GET /api/v2/tuval/ara?q=: canvas cards, notes, board cards and drawing labels of every project (for Ctrl+K)."""
    words = _fold(q).split()
    if not words or len(" ".join(words)) < 2:
        return {"sonuc": []}
    names = {p.get("id"): p.get("ad", "") for p in io.read_json(io.vpath("projeler"), []) if isinstance(p, dict)}
    hits: list[dict[str, Any]] = []

    def add(kind: str, title: str, more: str, pid: str, ident: str, view: str) -> None:
        if all(w in _fold(title + " " + more) for w in words):
            hits.append(
                {
                    "tur": kind,
                    "baslik": title[:120],
                    "alt": (names.get(pid) or pid)[:80],
                    "proje": pid,
                    "id": ident,
                    "gor": view,
                }
            )

    for pid, layer in _canvases(io).items():
        if not isinstance(layer, dict):
            continue
        for n in (layer.get("durum") or {}).get("dugumler") or []:
            if isinstance(n, dict):
                add("Tuval", str(n.get("baslik", "")), str(n.get("not", "")), pid, str(n.get("id")), "tuval")
        for k in (layer.get("tahta") or {}).get("kartlar") or []:
            if isinstance(k, dict):
                add("Tahta", str(k.get("baslik", "")), str(k.get("metin", "")), pid, str(k.get("id")), "pano")
        for e in layer.get("cizim") or []:
            if isinstance(e, dict) and e.get("type") == "text" and not e.get("isDeleted"):
                add(MSG["cizim"], str(e.get("text", "")), "", pid, str(e.get("id")), "cizim")
    return {"sonuc": hits[:60]}


# ---------------------------------------------------------------- "Anlamini cikar": the sketch read for its meaning
SKETCH_HOW = (
    "Sketch read request. Call sketch_read(project_id) to see the drawing (picture + element list), then propose the "
    "plan with canvas_propose: add one card per real piece of work (its pictures by id in the add op's malzeme), "
    "link them in order. Fold notes into the work they are about, ask (human_ask) instead of inventing work for an "
    "unclear shape, leave decorations out."
)


def sketch_meaning(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/cizim-anla {proje, ozen, els, gorsel, niyet, duzelt, onceki, cevap, asistan}: the person
    asks what their drawing means. The picture and the plain element list are kept for sketch_read; then a pasted
    answer is checked, or the agent gets it in its inbox, or the model the care level picks reads it. No model: the
    recipe card (the same prompt for any chat assistant) and the screen's rule reading stay."""
    _human(headers)
    pid = _key(req.get("proje"))
    ozen = str(req.get("ozen") or "dengeli")
    if ozen not in cizim_anla.OZENLER:
        raise Refuse(400, MSG["bad"])
    els = req.get("els") if isinstance(req.get("els"), list) else []
    if len(els) > 5000:
        raise Refuse(400, MSG["bad"])
    ogeler = cizim_anla.sadelestir(els)
    png = str(req.get("gorsel") or "")
    if png and (not png.startswith("data:image/png;base64,") or len(png) > 11 * 1024 * 1024):
        raise Refuse(400, MSG["bad"])
    niyet, duzelt = str(req.get("niyet") or "")[:2000], str(req.get("duzelt") or "")[:1000]
    name = cizim_anla.resim_yaz(io, pid, png) if png else None
    cizim_anla.kroki_yaz(io, pid, name, ogeler, niyet, duzelt)
    onceki = req.get("onceki") if isinstance(req.get("onceki"), dict) else None
    tarif = cizim_anla.istem_metni(ogeler, niyet, onceki, duzelt)
    if req.get("cevap"):
        got = cizim_anla.ayristir(str(req["cevap"])[:60000], ogeler)
        return {"ok": bool(got), "sonuc": got, "neden": "" if got else "anlasilmadi", "gonderilen": 0}
    if ozen == "ajan":
        who = str((req.get("asistan") or {}).get("id") or "")[:40]
        msgs = io.read_for_write(io.vpath("mesajlar"))
        body = "\n".join(
            [f"{MSG['ask']} - {pid}", niyet, "---", SKETCH_HOW] + ([f"Fix note: {duzelt}"] if duzelt else [])
        )
        msgs.append(
            {
                "id": io.new_id("m"),
                "tarih": io.now(),
                "yazan": "sen",
                "metin": body[:10000],
                "ekler": [],
                "etiket": "tuval",
                "okundu": False,
                "yanitlar": [],
                "proje": pid,
                "hedef": who,
            }  # fmt: skip
        )
        io.write_json(io.vpath("mesajlar"), msgs)
        return {"ok": True, "bekliyor": True, "gonderilen": 1}
    who = cizim_anla.okuyucu(io, ozen, pid)
    store = getattr(io, "STORE", None)
    if who is None or store is None:
        return {"ok": False, "neden": "model_yok", "tarif": tarif, "gonderilen": 0, **cizim_anla.herkese(io, pid)}
    from pano_core import dispatch  # noqa: PLC0415 - dispatch imports ajanlar, which imports kart
    from pano_core.kart import Hata, kilitsiz  # noqa: PLC0415

    who.pop("_kayit")
    istem = tarif

    def oku(gorseller: list[str] | None) -> dict[str, Any]:
        # the one gate (d1): decision trace, day cap, outside network; the care level sets the answer ceiling
        return dispatch.dispatch(
            store,
            {"kind": "human", "id": "sen"},
            etiket=None if cizim_anla._gizli_proje(io, pid) else "public",
            istem=istem,
            rol="cizim",
            ref=pid,
            taki="api:" + str(who["id"]),
            gorseller=gorseller,
            ozen_=ozen,
        )

    gorsuz = False
    try:
        with kilitsiz():  # a reading takes up to minutes: the desk's saves never wait on it
            try:
                ans = oku([png] if png else None)
            except Hata as e:
                if (e.data or {}).get("kod") != 400 or not png:
                    raise
                gorsuz = True  # a model that cannot see pictures still reads the element list
                ans = oku(None)
    except Hata as e:
        neden = "tavan" if e.code == "BUDGET_CAP" else "ulasilamadi"
        return {"ok": False, "neden": neden, "okuyan": who, "tarif": tarif, "gonderilen": 0 if neden == "tavan" else 1}
    who = cizim_anla.okuyan(io, str(ans.get("agent") or ""), who)
    got = cizim_anla.ayristir(ans["text"], ogeler)
    if got is None:
        return {"ok": False, "neden": "yarim" if ans.get("yarim") else "anlasilmadi", "okuyan": who, "tarif": tarif,
                "gonderilen": 1}  # fmt: skip
    return {"ok": True, "sonuc": got, "okuyan": who, "yarim": bool(ans.get("yarim")), "gorsuz": gorsuz,
            "gonderilen": 1}  # fmt: skip


SHOW_FIX_HOW = (
    "The person marked the canvas in orange and wrote what to fix. Call sketch_read(project_id): canvas_fix has the "
    "marked picture, the note and the marked cards. Answer with canvas_propose (rename, link, move, add, remove)."
)


def show_fix(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/goster-duzelt {proje, not, kartlar: [card id], gorsel, asistan: {id}} (d8 over the canvas,
    ohmygame's annotate-and-send): the person draws on the canvas and writes what is wrong; the marked picture is kept
    for sketch_read (canvas_fix) and the note goes to the agent's inbox. Its canvas_propose answers it, as a ghost."""
    _human(headers)
    pid = _key(req.get("proje"))
    note = str(req.get("not") or "").strip()[:1000]
    nodes = {n["id"]: n for n in (state(io, pid)["durum"] or {}).get("dugumler") or [] if isinstance(n, dict)}
    asked = dict.fromkeys(str(x)[:40] for x in (req.get("kartlar") or [])[:12])
    cards = [{"id": i, "baslik": str(nodes[i].get("baslik") or "")[:120]} for i in asked if i in nodes]
    png = str(req.get("gorsel") or "")
    if (not note and not cards) or (png and (not png.startswith("data:image/png;base64,") or len(png) > 11 * 1024**2)):
        raise Refuse(400, MSG["bad"])
    name = cizim_anla.resim_yaz(io, pid, png) if png else None
    cizim_anla.tuval_duzelt_yaz(io, pid, name, note, cards)
    who = str((req.get("asistan") or {}).get("id") or "")[:40]
    lines = [f"{MSG['show_fix']} - {pid}", note] + [f"- {c['baslik']} ({c['id']})" for c in cards]
    msgs = io.read_for_write(io.vpath("mesajlar")) if os.path.exists(io.vpath("mesajlar")) else []
    msgs.append(
        {
            "id": io.new_id("m"),
            "tarih": io.now(),
            "yazan": "sen",
            "metin": "\n".join([*lines, "---", SHOW_FIX_HOW])[:10000],
            "ekler": [],
            "etiket": "tuval",
            "okundu": False,
            "yanitlar": [],
            "proje": pid,
            "hedef": who,
        }
    )
    io.write_json(io.vpath("mesajlar"), msgs)
    return {"ok": True, "gonderilen": 1, "kartlar": len(cards), "mesaj": MSG["fix_sent"]}


def sketch_readers(io: Any, pid: str) -> dict[str, Any]:
    """GET /api/v2/tuval/okuyucular?proje=: which connection reads at each care level (names only)."""
    return cizim_anla.herkese(io, _key(pid))


def materials(io: Any, req: dict[str, Any], headers: Any) -> dict[str, Any]:
    """POST /api/v2/tuval/malzeme {proje, resimler: [{oge, veri}], linkler: [/api/ek?ad=...]}: the drawing's pictures
    become the project's files (attachments, and a copy in the project's own folder); answer {oge: /api/ek?ad=...}.
    linkler: pictures already saved with the drawing (an agent's card brought them) get the folder copy too."""
    _human(headers)
    pid = _key(req.get("proje"))
    for u in (req.get("linkler") or [])[:24]:
        m = cizim_anla.TV_AD.match(str(u))
        if m and os.path.isfile(os.path.join(cizim_anla._klasor(io, pid), m.group(1))):
            cizim_anla.proje_klasorune(io, pid, m.group(1))
    out: dict[str, str] = {}
    for r in (req.get("resimler") or [])[:24]:
        if not isinstance(r, dict):
            continue
        name = cizim_anla.resim_yaz(io, pid, str(r.get("veri") or ""))
        if name:
            cizim_anla.proje_klasorune(io, pid, name)
            out[str(r.get("oge"))[:40]] = "/api/ek?ad=" + name
    return {"ok": True, "malzeme": out}


def sketch_read(io: Any, pid: str, headers: Any) -> dict[str, Any]:
    """GET /api/v2/tuval/kroki?project_id= (MCP sketch_read): the last sketch sent to be read, or the saved drawing's
    elements. A private project's drawing never goes to an agent."""
    pid = _key(pid)
    if _is_agent(headers) and cizim_anla._gizli_proje(io, pid):
        return {"ok": False, "error": {"code": "SCOPE_DENIED", "message": "This project is private: its drawing "
                "goes only to a model on this computer."}}  # fmt: skip
    got = cizim_anla.kroki_oku(io, pid)
    if got is None:
        return {"ok": False, "error": {"code": "NOT_FOUND", "message": "This project has no drawing yet."}}
    return {"ok": True, "data": got}


# ---------------------------------------------------------------- routing (server.py calls cevapla)
def vendor_file(path: str) -> tuple[bytes, str] | None:
    """GET /v2/vendor/<excalidraw|three>/<file>: Excalidraw 0.17.6 + React, three.js 0.160.0 from our own server."""
    rel = path[len("/v2/vendor/") :]
    if (
        not re.fullmatch(r"[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+){1,3}", rel)
        or ".." in rel
        or rel.split("/")[0] not in VENDOR_PKGS
    ):
        return None
    f = os.path.join(VENDOR, *rel.split("/"))
    kind = VENDOR_TYPES.get(os.path.splitext(f)[1])
    if not kind or not os.path.isfile(f):
        return None
    with open(f, "rb") as fh:
        return fh.read(), kind


GETS = {
    "/api/v2/tuval/durum": lambda io, q, h: state(io, q.get("proje", "")),
    "/api/v2/tuval/uyarilar": lambda io, q, h: {"uyarilar": warnings(state(io, q.get("proje", ""))["durum"] or {})},
    "/api/v2/tuval/hesap": lambda io, q, h: numbers(state(io, q.get("proje", ""))["durum"] or {}),
    "/api/v2/tuval/ajanlar": lambda io, q, h: {"ajanlar": agents(io)},
    "/api/v2/tuval/ara": lambda io, q, h: search(io, q.get("q", "")),
    "/api/v2/tuval/oneriler": lambda io, q, h: proposals(io, q.get("proje", "")),
    "/api/v2/tuval/gunluk": lambda io, q, h: run_log(io, q.get("proje", ""), q.get("kart", "")),
    "/api/v2/tuval/okuyucular": lambda io, q, h: sketch_readers(io, q.get("proje", "")),
    "/api/v2/tuval/kroki": lambda io, q, h: sketch_read(io, q.get("project_id") or q.get("proje", ""), h),
}
POSTS = {
    "/api/v2/tuval/kaydet": save,
    "/api/v2/tuval/adim-bagla": link,  # canvas steps; /api/v2/tuval/bagla is the work engine's (cards)
    "/api/v2/tuval/ata": assign,
    "/api/v2/tuval/konum": place,
    "/api/v2/tuval/sifirla": reset_sample,
    "/api/v2/tuval/asistan": ask,
    "/api/v2/tuval/oneri-kapat": close_proposal,
    "/api/v2/tuval/el-yazisi": read_handwriting,
    "/api/v2/tuval/ajan-test": agent_test,
    "/api/v2/tuval/ajan": agent_add,
    "/api/v2/tuval/cizim-anla": sketch_meaning,
    "/api/v2/tuval/malzeme": materials,
    "/api/v2/tuval/goster-duzelt": show_fix,
}


class _Io:
    """server.py's helpers (read_json, write_json, vpath, now, LOCK ...) seen as attributes."""

    def __init__(self, g: dict[str, Any]) -> None:
        self.__dict__.update(g)


def cevapla(g: Any, method: str, raw_path: str, body: Any, headers: Any) -> tuple[int, Any, str] | None:
    """One call from server.py: (status, body, content type) or None when the path is not a canvas route."""
    io = _Io(g) if isinstance(g, dict) else g
    u = urlparse(raw_path)
    path = u.path
    if method == "GET" and path.startswith("/v2/vendor/"):
        got = vendor_file(path)
        return (200, got[0], got[1]) if got else (404, {}, "")
    table = GETS if method == "GET" else POSTS
    fn = table.get(path)
    if fn is None:
        return None
    try:
        if method == "GET":
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            return 200, fn(io, q, headers), ""
        if isinstance(g, dict):  # own hook: take the lock here; the desk's MountIO calls with its lock already held
            with io.LOCK:
                return 200, fn(io, body if isinstance(body, dict) else {}, headers), ""
        return 200, fn(io, body if isinstance(body, dict) else {}, headers), ""
    except Refuse as e:
        return e.code, {"ok": False, "hata": str(e)}, ""
    except (KeyError, ValueError, TypeError) as e:
        return 400, {"ok": False, "hata": MSG["bad"] + f" ({type(e).__name__})"}, ""
