"""Ellipix desk: the Pano 2.0 work desk as a product copy.

Standard library only. Serves the Pano 2.0 front end (web/) and its JSON API from one data folder.
The data folder must carry a KOPYA.json marker (written by snapshot.py or shipped with the sample),
so the server can never be pointed at an original Pano data folder by mistake.

Safety rule (tested in tests/test_desk.py): this server writes only inside its own data folder and
never talks to the outside world. Every Pano action that would wake an agent, run a tool, call a model,
send a Telegram message or touch scheduled tasks answers {"kapali": true} with an honest message.

Run:  python apps/desk/server.py --data apps/desk/sample --port 7798
"""

from __future__ import annotations

import argparse
import atexit
import base64
import faulthandler
import hashlib
import hmac
import importlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from datetime import datetime
from html import escape as html_escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
_SHARED = os.path.normpath(os.path.join(HERE, "..", "..", "packages", "shared", "src"))
if os.path.isdir(_SHARED) and _SHARED not in sys.path:
    sys.path.append(_SHARED)  # the repository layout run by a plain python; the portable package ships rota_shared
_KURULU = os.path.normpath(os.path.join(HERE, "..", "mcp"))  # an install run by the system python3 (Linux, Mac)
if os.path.isdir(os.path.join(_KURULU, "rota_shared")) and _KURULU not in sys.path:
    sys.path.append(_KURULU)
import medya  # noqa: E402
from pano_core import (  # noqa: E402
    agent_panel,
    arac_onay,
    defter,
    ders_devri,
    gecmis,
    guvenlik,
    icerik_kaynak,
    kart,
    kimlik,
    kurallar,
    onam,
    route_aliases,
    yetenek,
)

# shortcut: mounted here while the core route list has another lane's edits; upgrade by adding this module to that list
kart.ROUTES.update(agent_panel.ROUTES)
kart.ROUTES.update(icerik_kaynak.ROUTES)
from rota_shared import masada, meta  # noqa: E402
from store import FileStore, ReadOnly, VersionConflict, atomic_write  # noqa: E402

WEB = os.path.join(HERE, "web")
MSG = json.load(open(os.path.join(HERE, "messages.json"), encoding="utf-8"))

# Filled by configure(); module level so tests can call configure() and use Handler directly.
CFG: dict[str, Any] = {"data": "", "port": 7798, "kind": "sample", "origins": set(), "roots": {}, "live": False}
LOCK = threading.RLock()  # re-entrant: mounted modules (WS-3 canvas) take it again inside a write
STORE: Any = None
GUARD: Any = None  # yerel/esitleme.Guard on the person's own install (#338); None elsewhere
REQ = threading.local()  # per-request actor
# e2e only: a request or an unaccepted connection older than this many seconds dumps every thread's stack to stderr
# (CI 40429414410: a new connection got no answer for 60-70 s on the 4-core runner; the dump names the culprit)
STALL_S = float(os.environ.get("ROTA_STALL_DUMP_S") or 0)
INFLIGHT: dict[int, tuple[float, str]] = {}  # thread id -> (start, "GET /path") while STALL_S is on
# hata avi (restart, guncelleme 401): a desk an update restarted keeps the person's cookie key, handed in memory
# by the updater; taken out of the environment at once so nothing this desk starts ever sees it
_HANDED = os.environ.pop("ROTA_INSAN_SIRRI", "")
SECRET = _HANDED if len(_HANDED) >= 32 else kimlik.new_secret()
PREVIOUS: tuple[str, ...] = ()  # O2 / G-03: the cookie secret of this desk's previous run (unkeyed desks, main())
SECRET_FILE = ".insan-oturum"  # noqa: S105 - a file name; in the data folder, owner-only: lets an open page survive a restart
# Tur 1 (audit 1c): the desktop install gives the desk its local agent key (yerel/runtime.local_token); with a key, a
# request with neither the person's cookie nor the key is a stranger and reaches no /api/ route. Without one (sample,
# beta behind its own login, tests) the old rule stays: a cookieless request is an agent.
AGENT_KEY = os.environ.get("ROTA_AGENT_TOKEN", "")
# Tur 2a (f): the window key of whoever started this desk (runtime.start hands it over in memory); the person's cookie
# then comes only with a ticket it signed (kimlik.ticket). A desk with the local key and no window key makes no person.
PENCERE = os.environ.get("ROTA_PENCERE", "")
USED_TICKETS: set[str] = set()
OPEN_TO_STRANGERS = ("/api/v2/kimlik",)
# G-01: always answer a live connection (who am I, may I) even when its switch is off; the gate itself decides
CONNECTION_FREE = ("/api/v2/oturum", "/api/v2/baglantilar/kapi", "/api/v2/kim", "/healthz", arac_onay.ROUTE)
# reads that list every project: a connection limited to some projects gets them only through the scoped tools
CONNECTION_WIDE = ("/api/veri", "/api/v2/akis", "/api/v2/gecmis", ders_devri.ROUTE)
RADAR_FINDINGS_ROUTE = "/api/v2/radar/onemli"  # read-only Radar findings; a project-limited connection reads it too
KEYS_DIR: str | None = None  # tests point this at a folder; None = <platform home>/anahtarlar on a local install


def connection_keys() -> Any:
    """The folder of live connection keys (packages/connect: one file per connection, Undo moves it to iptal/)."""
    from pathlib import Path  # noqa: PLC0415

    if KEYS_DIR is not None:
        return Path(KEYS_DIR)
    if CFG.get("kind") not in ("yerel", "local"):
        return None
    try:
        from yerel import runtime as local_runtime  # noqa: PLC0415 - local install only

        d = local_runtime.platform_home() / local_runtime.KEYS_DIR
    except (ImportError, OSError):
        return None
    return d if d.is_dir() else None  # the local runtime's "is this my desk?" (a hash, no data)


ROOTS = ("veri", "raporlar", "bilgi", "belgeler", "projeler", "paylasim", "ses", "zanaat", "kucuk")

LISTS = (
    "gorevler sorular basarilar isler mesajlar projeler depo temizlik inbox oneriler acil lonca icerik fikirler "
    "katkilar istekler is_fikirleri kart_isler"
).split()
LONG_CACHE = "public, max-age=31536000, immutable"
OBJECTS = "x durum sinyal toplanti doktor bekci sorunlar koordinator bilgi_bolumleri kapanis".split()
WRITABLE = ("gorevler", "sorular", "projeler", "depo")
ALLOWED_FIELDS = (
    "yapildi yapildi_tarih cevap cevap_tarih durum not is_durumu sonuc sonuc_notu sonuc_tarih his asama "
    "sonlandirma deneme_baslangic hassas yalniz_burada"
).split()
IMAGE_TYPES = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/gif": ".gif"}
SECTIONS = (
    "bugun kontrol projeler tuval radar kurulum bilgi icerik lonca ses belgeler arsiv yonetim".split()
)  # menu keys the settings may list
SETTINGS_DEFAULT: dict[str, Any] = {
    "kurulum_bitti": True,
    "dil": "tr",
    "tema": "gece",
    "ajan": {"ad": "Asistan", "tur": "claude-code", "model": "", "adlar": {"tr": "Asistan", "en": "Assistant"}},
    "bolumler": ["bugun", "projeler", "radar", "bilgi", "icerik"],
    "siklik": {},
    "roller": ["yonetmen"],
    "harita": False,  # Tur 3 PR 7: the canvas mini map stays closed until the person opens it
    "sabit_projeler": [],  # Tur 3 PR 5: pinned in the left menu; a file without it = none pinned
    "is_rolleri": [],  # #302: work roles the admin added to the ready list (Editor, Designer, ...)
}
AGENT_KINDS = ("claude-code", "codex", "gemini-cli", "cursor", "opencode", "yerel", "api")

SAMPLE_ROUTE = "/api/v2/ornek-alan"  # local install: open the made-up sample beside the real workspace
AGENT_ROUTE = "/api/v2/ajan-bagla"  # local install: connect the person's own agent app (yerel/ajan_bagla.py)
try:  # #338: synced folder, a second computer, the sync app's conflict copies (the route lives in its module)
    sync_guard: Any = importlib.import_module("yerel.esitleme")
except ImportError:  # a copy without the local install package
    sync_guard = None
try:  # Radar > Routines on the own install (the route lives in its module, ADR 0002)
    ROUTINE_ROUTE: str = importlib.import_module("yerel.routines").ROUTE
except ImportError:  # a copy without the local install package
    ROUTINE_ROUTE = ""
try:  # Knowledge > Sounds: the person's own linked sound library (read from its folder, nothing copied)
    sound_library: Any = importlib.import_module("yerel.sound_library")
except ImportError:  # a copy without the local install package
    sound_library = None
try:  # Connections > Agents > MCP servers: names only, read from the agent apps' own config files
    mcp_servers: Any = importlib.import_module("yerel.mcp_servers")
except ImportError:  # a copy without the local install package
    mcp_servers = None
DATA_FOLDER_ROUTE = "/api/v2/veri-klasoru"  # local install: Settings > Your data (yerel/veri_klasoru.py)
OWN_ROUTE = "/api/v2/kendi-alan"  # the sample desk on this computer: back to the person's own workspace
FOLDER_ROUTE = (
    "/api/v2/calisma-klasoru"  # local install: the work folder ("Kendi alanimi kur"), same as `ellipix folder`
)
# POST endpoints with outside effects in the original Pano -> disabled here (message key per endpoint).
DISABLED = {
    "/api/v2/sef": "w_sef",
    "/api/v2/uygula": "w_uygula",
    "/api/v2/kart-is": "w_kartis",
    "/api/v2/icerik-fikri": "w_icerik_fikri",
    "/api/v2/plan": "w_plan",
    "/api/v2/hizli-tarama": "w_hizli",
    "/api/radar-tara": "w_radar",
    "/api/kalkan": "w_kalkan",
    "/api/kural": "w_kural",
    "/api/sinyal": "w_sinyal",
    "/api/klasor-ac": "w_klasor",
    "/api/v2/klasor-ac": "w_klasor",
    "/api/v2/lisans": "w_lisans",
    "/api/v2/konu": "w_konu",
    "/api/ses-akilli": "w_ses",
    "/api/v2/onay-ekle": "w_onay_ekle",
}


def hosted() -> bool:
    """Audit T16-17 #9: a sample copy served to other people (the live beta: --origin names a public address), not the
    sample desk the local install opens on the person's computer. It refuses the routes of the person's own computer
    exactly as the cloud does (rota_shared.masada.DESK_ONLY): pack scripts, agent CLIs, browsers, package tests, folder
    imports and undo never run on a server's disk for a visitor."""
    own = ("http://localhost:", "http://127.0.0.1:", "http://[::1]:")
    return CFG["kind"] == "sample" and not CFG.get("yerel_ornek") and any(not o.startswith(own) for o in CFG["origins"])


def off_msg(what: str) -> str:  # one refusal, worded for where the person is (web copy, sample desk, own install)
    key = "off_yerel" if CFG["kind"] in ("yerel", "local") else "off_ornek" if CFG.get("yerel_ornek") else "off"
    return t(key, what=what)


def w_to_agent(req: dict[str, Any], text: str, tag: str) -> dict[str, Any]:
    """Own install: the request becomes a message the person's connected agent reads with inbox_list."""
    w_message({"metin": text, "etiket": tag, "ekler": req.get("ekler"), "proje": req.get("proje")})
    return {"ok": True, "ajana": True}


def w_reveal(req: dict[str, Any]) -> dict[str, Any]:
    """Own install: open the folder in the file manager; anything outside the data folder falls back to it."""
    from pathlib import Path  # noqa: PLC0415 - own install only

    from yerel.os_adapters import reveal  # noqa: PLC0415 - own install only

    target = CFG["data"]
    head, _, rest = str(req.get("p") or "").replace("\\", "/").partition("/")
    own = next((p for p in load("projeler", []) if req.get("k") == "projeler" and isinstance(p, dict)
                and p.get("klasor") and folder_key(str(p.get("id"))) == head), None)  # fmt: skip
    if own or (
        req.get("id")
        and (
            own := next(
                (
                    p
                    for p in load("projeler", [])
                    if isinstance(p, dict) and p.get("id") == req["id"] and p.get("klasor")
                ),
                None,
            )
        )
    ):
        # a project with its own folder (Documents/Ellipix/<name>) lives outside the data folder
        cand = os.path.join(str(own["klasor"]), rest) if rest else str(own["klasor"])
        while not os.path.isdir(cand) and len(cand) > len(str(own["klasor"])):
            cand = os.path.dirname(cand)
        return {"ok": reveal(Path(cand))}
    rel = "/".join(str(req.get(k) or "") for k in ("k", "p") if req.get(k)) or (
        f"projeler/{folder_key(str(req['id']))}" if req.get("id") else ""  # the folder is the id's key, not the id
    )
    if rel:
        try:
            cand = medya.safe_path(CFG["data"], rel)
            # a part not made yet (the incoming folder before the first file): its nearest existing folder in the data
            inside = os.path.normcase(os.path.realpath(CFG["data"])) + os.sep
            while not os.path.isdir(cand) and os.path.normcase(cand).startswith(inside):
                cand = os.path.dirname(cand)
            target = cand if os.path.isdir(cand) else target
        except ValueError:
            pass
    return {"ok": reveal(Path(target))}


def w_content_idea(req: dict[str, Any]) -> dict[str, Any]:
    """Own install: the idea cards land under Content now; the person's agent also hears of it, when one reads."""
    bulgu = req.get("bulgu") if isinstance(req.get("bulgu"), dict) else {}
    note = str(req.get("not") or "")
    data = load_w("hizli_tarama")
    row = icerik_kaynak.add_idea(data, icerik_kaynak.idea_row(bulgu, note, lang()))
    save("hizli_tarama", data)
    w_to_agent(req, t("ajan_icerik", ne=json.dumps(bulgu, ensure_ascii=False)[:1500], note=note[:500]), "icerik")
    return {"ok": True, "ajana": True, "fikir": row["id"]}


# Own install (kind yerel): these reach the person's own agent instead of being refused (hata avi #6).
TO_AGENT = {
    "/api/v2/icerik-fikri": lambda r: w_content_idea(r),
    "/api/sinyal": lambda r: w_to_agent(r, t("ajan_sinyal"), "sinyal"),
    "/api/v2/sef": lambda r: w_to_agent(
        r, str(r.get("metin") or r.get("is") or ""), str(r.get("etiket") or r.get("is") or "sef")
    ),
    "/api/v2/uygula": lambda r: w_to_agent(
        r, t("ajan_uygula", refs=", ".join(map(str, r.get("secili") or [])) or "-"), "uygula"
    ),
    "/api/v2/kart-is": lambda r: w_to_agent(
        r,
        t(
            "ajan_kartis",
            baslik=str(r.get("baslik") or r.get("kart") or "")[:200],
            notu=str(r.get("not") or "")[:2000],
            link=str(r.get("link") or "")[:500],
        ),
        "kart-is",
    ),
    "/api/v2/klasor-ac": w_reveal,
    "/api/klasor-ac": w_reveal,
}

PLACEHOLDER = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180" viewBox="0 0 320 180">'
    '<rect width="320" height="180" fill="#1F2D39"/><text x="160" y="96" fill="#A7A39B" font-family="sans-serif" '
    'font-size="14" text-anchor="middle">file not in this copy</text></svg>'
)


# Required parts of the desk: plain imports, so a broken one stops the desk at start instead of switching a check off
# (#423 item 1: with `baglantilar` missing, a removed connection's key still worked). Only Radar below is optional.
from hesap import routes as account_routes  # noqa: E402  (WS-7: /api/v2/hesap/*, /api/v2/yonetici/*)
from hesap import yontem as method  # noqa: E402  (#415: /api/v2/yontem/haklar, /adim)

# Mount point for a section's page script (/v2 serves it before the copy banner): a launcher adds its own here,
# e.g. hesap/server.py adds the Account page. Its routes need none: account_routes above answers them.
PAGE_SCRIPTS: list[str] = []
from pano_core import (  # noqa: E402  baglantilar: per-connection switch on every path (Tur 2b, G-01); radar_proje: Radar -> "Projeye cevir"
    ajan_kapisi,  # noqa: E402  (ADR 0003)
    baglantilar,
    duzen,
    radar_proje,
    takvim_google,  # noqa: E402  (#99: Google Calendar, /api/v2/takvim-google/*)
    teslim_masa,
    xmasa_proje,  # noqa: E402  (#457 X5: a shared X post -> a card in the X content project)
)
from pano_core import ayarlar as my_rules  # noqa: E402  (WS-4: /api/v2/kurallarim)
from pano_core import bayrak as flags  # noqa: E402  (BDA T2: /api/v2/bayraklar, Settings > Experimental)
from pano_core import drive as drive_routes  # noqa: E402  (Tur 4: Google Drive, /api/v2/drive/*)
from pano_core import geri as undo_capture  # noqa: E402  (Tur 11 I5: what one request wrote, item by item)
from pano_core import ilk_deneyim as first_run  # noqa: E402  (WS-4: /api/v2/ilk-deneyim)
from pano_core import kart as work_engine  # noqa: E402  (WS-2)
from pano_core import source_catalog as sources  # noqa: E402  (Knowledge > Sources two layers, capability_search)

# ADR 0003: deny by default for agents; the allowlist and why each route is on it: pano_core/ajan_kapisi.py
AGENT_ROUTES = ajan_kapisi.rotalar()
AGENT_STATIC = ajan_kapisi.STATIK

from pano_core import kisi_karti as person_card  # noqa: E402  (WS-8/WS-4 #271: /api/v2/kisi-karti)
from pano_core import teslim as delivery  # noqa: E402  (d6: delivery pack, approval screen, local preview)
from pano_core import tuval as canvas_routes  # noqa: E402  (WS-3: canvas routes, vendor files)
from rota_shared import teslim as delivery_rules  # noqa: E402

work_engine.KILIT = LOCK  # a paid service call lets go of it (uretim.baslat, kart.kilitsiz)

# Founder view (Tur 1, #351): the internal sections' data (raw change log, system state, routine diagnostics) reaches
# only the founder at the browser: the owner's own copy (KOPYA kind "owner") or a desk linked to the cloud account whose
# role is founder (set on the server, never through this API). Everyone else gets the user view, whatever the page asks.
FOUNDER_ONLY_DATA = (
    "degisiklikler",
    "durum",
    "sorunlar",
    "nabiz",
    "koordinator",
    "fikirler",
    "is_fikirleri",
    "rutin_hata",
    "tarama_bekci",
    "telegram_tercih",
)


def founder_desk() -> bool:
    return bool(account_routes.founder(CFG["data"]))  # the account's role, never the folder kind (audit I4)


sys.path.append(os.path.join(os.path.dirname(HERE), "radar"))  # WS-9: the product Radar (apps/radar/desk_mount.py)
try:
    import desk_mount as radar_mount  # noqa: E402
except ImportError:
    radar_mount = None
try:
    import ceviri as radar_dil  # noqa: E402  (#367: Radar text in the language the screen reads now)
except ImportError:
    radar_dil = None


def my_rules_paths() -> set[str]:
    """WS-4's settings module answers My rules, templates (/api/v2/sablonlar) and Radar reactions
    (/api/v2/radar-tepki); a build without a route simply does not list it."""
    names = ("ROUTE", "TEMPLATE_ROUTE", "RADAR_ROUTE")
    return {p for p in (getattr(my_rules, n, None) for n in names) if isinstance(p, str)}


class Refused(Exception):
    """An action this copy does not perform (answered with kapali: true)."""


# ---------------------------------------------------------------- config and files
def configure(data: str, port: int = 7798, origins: tuple[str, ...] = (), masa: bool = True) -> None:
    """``masa=False``: the cloud runs this code for a workspace (apps/api desk_bridge); the person's desk layer
    (sealed approvals from this machine's vault, the canary file) belongs to their own computer only."""
    if masa and os.environ.get("ROTA_TEST_RUN") and not os.environ.get("ELLIPIX_HOME"):  # G26: never the real home
        raise SystemExit("a test run starts a desk only with its own ELLIPIX_HOME")
    data = os.path.realpath(data)
    marker = os.path.join(data, "KOPYA.json")
    if not os.path.isfile(marker):
        raise SystemExit(f"refusing to serve {data}: no KOPYA.json marker (use snapshot.py or the sample folder)")
    mark = read_json(marker, {})
    kind = mark.get("kind")
    if kind not in ("sample", "owner", "local", "yerel"):
        raise SystemExit("KOPYA.json: kind must be 'sample', 'owner', 'local' or 'yerel'")
    live = mark.get("live") if kind == "owner" and isinstance(mark.get("live"), dict) else None
    roots = {r: os.path.join(data, r) for r in ROOTS}
    if live:  # owner live mode: read the original folders directly, never write them
        roots.update({r: os.path.realpath(str(live[r])) for r in ROOTS if live.get(r)})
    global STORE
    STORE = FileStore(roots["veri"], readonly=bool(live))
    if kind in ("yerel", "local") and not live and masa:
        STORE = keep_here_store(data, roots["veri"]) or STORE
    CFG.update(data=data, port=port, kind=kind, roots=roots, live=bool(live), api=str((live or {}).get("api", "")))
    STORE.proje_evi = new_project_home  # a project a plan opens gets the same Documents/Ellipix/<name> folder
    CFG["yerel_ornek"] = kind == "sample" and _local_sample(data)
    CFG["origins"] = {f"http://localhost:{port}", f"http://127.0.0.1:{port}", *[o.rstrip("/") for o in origins if o]}
    if not masa:
        return
    kimlik.COOKIE = kimlik.cookie_name(port)
    guvenlik.masa_kur(STORE, known_secrets)  # #406: signed approvals, canary, secrets kept from agents
    if not live:
        guvenlik.kanarya_ek(data)
        work_engine.koken_gocu(
            STORE
        )  # red line 1: rows from before the origin stamp get theirs (untraceable = private)


def known_secrets() -> list[str]:
    """#406 B-5: values no answer to an agent ever carries (the desk's keys and every live connection key)."""
    out = [SECRET, AGENT_KEY, PENCERE, *PREVIOUS]
    keys = connection_keys()
    for k in sorted(keys.glob("bag_*")) if keys is not None else []:
        try:
            out.append(k.read_text("utf-8").strip())
        except OSError:
            pass
    return [x for x in out if x]


def secret_file(data: str) -> str:
    """#441: in a synced folder (OneDrive...) the cookie secret lives on this computer only, never in the folder. A file
    left there by an older version is read once and moved out (moved, not deleted)."""
    inside_folder = os.path.join(data, SECRET_FILE)
    try:
        from yerel import esitleme  # noqa: PLC0415 - local install only
    except ImportError:
        return inside_folder
    if esitleme.provider(data) is None:
        return inside_folder
    here = esitleme.bu_bilgisayar(data)
    here.mkdir(parents=True, exist_ok=True)
    if os.path.isfile(inside_folder):  # never left behind in the folder; an older copy is kept beside, not lost
        keep = here / SECRET_FILE if not (here / SECRET_FILE).exists() else here / f"{SECRET_FILE}.{int(time.time())}"
        shutil.move(inside_folder, keep)
    return str(here / SECRET_FILE)


def remember_secret(data: str) -> None:
    """O2 without G-03: keep the previous run's cookie secret (owner-only file), save this run's for the next one."""
    global PREVIOUS
    f = secret_file(data)
    try:
        old = open(f, encoding="utf-8").read().strip()
    except OSError:
        old = ""
    PREVIOUS = (old,) if len(old) >= 32 and old != SECRET else ()
    try:
        fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            out.write(SECRET)
    except OSError as e:
        print(f"cookie secret not saved ({e}); an open page signs in again after a restart", file=sys.stderr)


def _local_sample(data: str) -> bool:
    """The sample desk the local install opens (own folder beside the person's data), not the hosted trial copy."""
    try:
        from yerel import veri_klasoru  # noqa: PLC0415

        return veri_klasoru.is_local_sample(data)
    except ImportError:
        return False


def keep_here_store(data: str, veri: str) -> Any:
    """#441: a data folder in OneDrive (or similar) gets the store that keeps "this computer only" projects here."""
    try:
        from yerel import esitleme, yalniz_burada  # noqa: PLC0415 - local install only
    except ImportError:
        return None
    if esitleme.provider(data) is None:
        return None
    me = esitleme.machine(keep=True)["id"]  # audit L4: made once, kept in this computer's config
    return yalniz_burada.YerelStore(veri, esitleme.bu_bilgisayar(data), me, lambda: t("yb_uzak"))


def kept_here() -> Any:
    """The YerelStore of a synced data folder (#441), else None."""
    return STORE if hasattr(STORE, "folder_keys") else None


def attachment_dir(owner: Any) -> str | None:
    """#441 audit L2: a new attachment of a "keep here" project (its row, or its id) is written on this computer
    first, never into the synced folder; None: the folder's veri/ekler as always."""
    here = kept_here()
    return here.ek_klasoru(owner) if here is not None and owner is not None else None


def dpath(*parts: str) -> str:
    here = kept_here()
    if len(parts) > 1 and parts[0] == "projeler" and here is not None and parts[1] in here.folder_keys():
        return os.path.join(str(here.kok), *parts)  # a "keep here" project's folder lives on this computer
    if parts and parts[0] in CFG["roots"]:
        return os.path.join(CFG["roots"][parts[0]], *parts[1:])
    return os.path.join(CFG["data"], *parts)


def vpath(name: str) -> str:
    return dpath("veri", name + ".json")


def load(name: str, empty: Any) -> Any:
    try:
        data, _ = STORE.oku(name)
    except (OSError, ValueError):
        return empty
    return empty if data is None else data


def load_w(name: str) -> Any:
    """Read for a write: remembers the version, so a lost race raises VersionConflict instead of losing data."""
    if CFG["live"]:
        raise Refused(t("salt_okunur"))
    data, version = STORE.oku(name)  # a broken file raises here and is never overwritten
    seen = (getattr(REQ, "client", None) or {}).get(name)
    if seen is not None and int(seen) != version:  # the browser read an older version: refuse before any change
        raise VersionConflict(name)
    versions = getattr(REQ, "versions", None)
    if versions is None:
        versions = REQ.versions = {}
    versions[name] = version
    return [] if data is None else data


def save(name: str, data: Any) -> None:
    work_engine.damgala(STORE, name, None, data)  # red line 1: every derived record leaves with its origin (F2)
    versions = getattr(REQ, "versions", None)
    if versions is None:
        versions = REQ.versions = {}
    before = versions.get(name)
    versions[name] = STORE.yaz(name, data, before)
    written = getattr(REQ, "written", None)
    if written is not None:
        written.append({"ad": name, "surum": versions[name]})


REPEATS = "tekrar_masa"  # F4: the answers of the last writes that came with a key (X-Rota-Anahtar)


def repeat_of(path: str, key: str) -> Any:
    """The answer a write with this key already got (an offline queue sending it again, a second tab), or None."""
    rows, _ = STORE.oku(REPEATS)
    return next((r["sonuc"] for r in rows or [] if r.get("anahtar") == key and r.get("yol") == path), None)


def remember_repeat(path: str, key: str, result: Any) -> None:
    rows, _ = STORE.oku(REPEATS)
    rows = [*(rows or []), {"anahtar": key, "yol": path, "sonuc": result, "t": now()}][-500:]
    STORE.yaz(REPEATS, rows, None)  # under the desk LOCK; no undo record (it is not the person's data)


def collection_of(path: str) -> str | None:
    """veri/<name>.json path -> collection name (so mounted modules that speak file paths use the store)."""
    real, base = os.path.realpath(path), os.path.realpath(dpath("veri"))
    name = os.path.basename(real)
    if os.path.dirname(real) == base and re.fullmatch(r"[a-z0-9_]+\.json", name):
        return name[:-5]
    return None


class MountIO:
    """What mounted modules (WS-3 canvas) see of this server: every veri/*.json read and write goes through the
    store (versions, history, read-only live view); everything else is the server module itself."""

    def __getattr__(self, name: str) -> Any:
        return globals()[name]

    @staticmethod
    def read_json(path: str, empty: Any) -> Any:
        n = collection_of(path)
        return load(n, empty) if n else read_json(path, empty)

    @staticmethod
    def read_for_write(path: str) -> Any:
        n = collection_of(path)
        if n is None:
            raise PermissionError("write outside the data folder")
        return load_w(n)

    @staticmethod
    def write_json(path: str, data: Any) -> None:
        n = collection_of(path)
        if n is None:
            return write_json(path, data)
        if n not in (getattr(REQ, "versions", None) or {}):
            load_w(n)  # takes the version (and the browser's check) before the write
        save(n, data)


def finding(card_id: str) -> dict[str, Any]:
    """One Radar finding for "Projeye cevir"; only the person's own install has a Radar."""
    if radar_mount is None:
        raise PermissionError(off_msg("Radar"))
    return radar_mount.card_for(CFG, card_id)


def mount_read(name: str, empty: Any) -> Any:
    if getattr(REQ, "writing", False):
        data = load_w(name)
        return data if data != [] or empty == [] else empty
    return load(name, empty)


def mount_write(name: str, data: Any) -> None:
    if name not in (getattr(REQ, "versions", None) or {}):
        load_w(name)
    save(name, data)


def versions_now() -> dict[str, int]:
    """Version of every collection in the data folder (the browser sends back what it read)."""
    folder = dpath("veri")
    out: dict[str, int] = {}
    if os.path.isdir(folder):
        for f in os.listdir(folder):
            if f.endswith(".json") and re.fullmatch(r"[a-z0-9_]+\.json", f):
                try:
                    out[f[:-5]] = STORE.oku(f[:-5])[1]
                except (OSError, ValueError):
                    continue
    return out


def client_versions(headers: Any, req: dict[str, Any]) -> dict[str, int] | None:
    raw = headers.get("X-Rota-Surum")
    if raw is None and isinstance(req.get("_surum"), dict):
        return {str(k): int(v) for k, v in req["_surum"].items()}
    if raw is None:
        return None
    try:
        got = json.loads(raw)
    except ValueError:
        raise ValueError("X-Rota-Surum") from None
    return {str(k): int(v) for k, v in (got or {}).items()}


UNDO_LOG = "geri_al.jsonl"


def undo_record(written: list[dict[str, Any]], path: str, key: str = "") -> str:
    """One undo group per request: which collections went to which version (desk saves) or, for the work engine,
    exactly which items and fields each write changed (pano_core.geri). `key` is the write's X-Rota-Anahtar."""
    rid = new_id("dg")
    row = {"id": rid, "zaman": now(), "kim": defter.who(actor()), "uc": path, "yazilar": written}
    if key:
        row["anahtar"] = key
    undo_append(row, json.dumps(row, ensure_ascii=False))
    return rid


def undo_append(row: dict[str, Any], line: str) -> None:
    """One undo line, under the folder lock: the keep-here mover rewrites these files under it, and a line appended
    in between was lost (audit Tur 12). The file is picked inside the lock, after any move that was running."""
    with STORE.kilit(), open(undo_log_for(row), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def undo_log_for(row: dict[str, Any]) -> str:
    """#441: an undo record of a "keep here" project stays on this computer."""
    here = kept_here()
    if here is not None and here.belongs(row, own_ids=False):
        os.makedirs(here.kasa.root, exist_ok=True)
        return os.path.join(here.kasa.root, UNDO_LOG)
    return dpath("veri", UNDO_LOG)


def undo_rows() -> list[dict[str, Any]]:
    rows = []
    here = kept_here()
    for f in (dpath("veri", UNDO_LOG), *([os.path.join(here.kasa.root, UNDO_LOG)] if here is not None else [])):
        if os.path.isfile(f):
            for line in open(f, encoding="utf-8", errors="replace"):
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    continue
    return rows


def w_undo(req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/geri-al {degisiklik_id}: put every collection of that change back, if nothing changed since."""
    rows = undo_rows()
    row = next((r for r in rows if r.get("id") and r.get("id") == req.get("degisiklik_id")), None)
    if row is None:
        raise KeyError("degisiklik_id")
    if any(r.get("geri_alinan") == row["id"] for r in rows):  # undo edge (b): its own answer, not "changed since"
        raise undo_capture.ZatenGeriAlindi(row["id"])
    out = undo_items(row) if any("degisim" in w for w in row["yazilar"]) else undo_versions(row)
    done = {"geri_alinan": row["id"], "zaman": now()}
    undo_append(done, json.dumps(done))  # append-only: the undo is a line of its own
    return out


# shortcut: undo puts back store collections only; files on disk (attachments, media) and the person-card files
# are not part of an undo record yet, pay by 2026-11-20 (Tur 12 undo edge c, docs/BORC.md)
def undo_versions(row: dict[str, Any]) -> dict[str, Any]:
    """A desk save's undo: every collection back to the version before it, if nothing changed since."""
    for w in row["yazilar"]:
        if STORE.oku(w["ad"])[1] != w["surum"]:
            raise VersionConflict(w["ad"])  # changed again since: undo would lose the newer work
    for w in row["yazilar"]:
        REQ.versions[w["ad"]] = w["surum"]
        prev = int(w.get("onceki", w["surum"] - 1))  # a work-engine request may write a collection twice
        if prev > 0:
            save(w["ad"], STORE.eski(w["ad"], prev))
        else:  # the write made this collection (a fresh workspace's first plan, hata avi Y7): back to empty
            save(w["ad"], [] if isinstance(STORE.oku(w["ad"])[0], list) else {})
    log_change("geri_al", {"id": row["id"], "ad": row.get("uc", "")}, "geri al\u0131nd\u0131")
    return {"ok": True, "geri_alinan": row["id"]}


def undo_items(row: dict[str, Any]) -> dict[str, Any]:
    """I5/I6: put back exactly what that request wrote, item by item; refuse (naming the item) when a later change
    touched it. The work log only grows (the undo is a new line) and the write's key stays spent."""
    names = list(dict.fromkeys(w["ad"] for w in row["yazilar"]))
    data = {n: load_w(n) for n in names}  # versioned: a race with another save raises instead of losing it
    for w in reversed(row["yazilar"]):
        data[w["ad"]] = undo_capture.geri_koy(w["ad"], data[w["ad"]], w["degisim"])  # raises Degisti
    for n in names:
        save(n, data[n])
    who = defter.who(actor())
    work_engine.olay(STORE, REQ.actor, "geri_al", row["id"], f"{who} undid: {row.get('uc', '')}")
    if row.get("anahtar"):

        def spent(rows: list[dict[str, Any]]) -> None:
            for r in rows:
                if r.get("key") == row["anahtar"] and r.get("path") == row.get("uc"):
                    r["geri_alindi"] = row["id"]

        work_engine.degistir(STORE, "tekrar_anahtarlari", [], spent)
    log_change("geri_al", {"id": row["id"], "ad": row.get("uc", "")}, "geri al\u0131nd\u0131")
    return {"ok": True, "geri_alinan": row["id"]}


def w_restore(req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/geri-yukle {ad, surum}: bring back a kept version (the current one is kept too)."""
    name, version = str(req.get("ad", "")), int(req.get("surum", 0))
    old = STORE.eski(name, version)
    load_w(name)
    save(name, old)
    log_change(name, {"id": f"{name}@{version}", "ad": name}, "eski s\u00fcr\u00fcm geri y\u00fcklendi")
    return {"ok": True}


def actor() -> dict[str, Any]:
    return getattr(REQ, "actor", None) or {"kind": "agent", "id": "ajan"}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def new_id(prefix: str) -> str:
    return prefix + "-" + time.strftime("%Y%m%d%H%M%S") + "-" + str(int(time.time() * 1000) % 1000)


def read_json(path: str, empty: Any) -> Any:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return empty


def read_for_write(path: str) -> Any:
    # a file that exists but cannot be parsed raises, so it is never overwritten with an empty list
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def inside(path: str, base: str) -> bool:
    real, base = os.path.realpath(path), os.path.realpath(base)
    return real == base or real.startswith(base + os.sep)


def inside_data(path: str) -> bool:
    if CFG["live"]:
        return False  # live view: nothing is written anywhere
    return inside(path, CFG["data"])


def readable(path: str) -> bool:
    return inside(path, CFG["data"]) or any(inside(path, r) for r in CFG["roots"].values())


def write_json(path: str, data: Any) -> None:
    if not inside_data(path):  # the one write path: never outside the copy
        raise PermissionError("write outside the data folder")
    if GUARD is not None and GUARD.read_only:
        raise ReadOnly(path)
    atomic_write(path, data)


def start_guard() -> None:
    """#338: the person's own folder only. Another computer active -> read-only before the first write."""
    global GUARD
    try:
        from pathlib import Path  # noqa: PLC0415

        from yerel import esitleme  # noqa: PLC0415 - local install only
    except ImportError:
        return
    GUARD = esitleme.Guard(Path(CFG["data"])).start()
    STORE.blocked = lambda: GUARD.read_only
    atexit.register(GUARD.release)


def log_change(lst: str, item: dict[str, Any], what: str, why: str = "", old: Any = "", new: Any = "") -> None:
    defter.write(STORE, actor(), lst, item, what, why, old=old, new=new)


def lang() -> str:
    # hata avi O10: the page's own language first (X-Rota-Dil), so an English screen never gets a Turkish refusal
    page = getattr(REQ, "dil", "")
    return page if page in ("en", "tr") else "en" if settings().get("dil") == "en" else "tr"


def t(key: str, **kw: Any) -> str:
    s = MSG[lang()].get(key) or MSG["tr"].get(key) or key
    return s.format(**kw) if kw else s


def settings() -> dict[str, Any]:
    d = json.loads(json.dumps(SETTINGS_DEFAULT))
    # the person's profile (name, mascot) comes along: the canvas shows it as every card's owner (#301)
    d.update({k: v for k, v in load("ayarlar_v2", {}).items() if k in d or k == "profil"})
    return d


def save_attachments(items: Any, owner: Any = None) -> list[str]:
    names: list[str] = []
    folder = attachment_dir(owner) or dpath("veri", "ekler")
    for e in (items or [])[:6]:
        m = re.match(r"data:(image/[a-z]+);base64,(.+)$", str((e or {}).get("veri", "")), re.S)
        if not m or m.group(1) not in IMAGE_TYPES:
            continue
        raw = base64.b64decode(m.group(2))
        if len(raw) > 8 * 1024 * 1024:
            continue
        raw = meta.temizle(raw, IMAGE_TYPES[m.group(1)])[0]  # #163: no GPS, device or author data travels on
        os.makedirs(folder, exist_ok=True)
        name = time.strftime("%Y%m%d-%H%M%S") + f"-{len(names)}" + IMAGE_TYPES[m.group(1)]
        with open(os.path.join(folder, name), "wb") as f:
            f.write(raw)
        names.append(name)
    return names


# ---------------------------------------------------------------- read model (/api/veri)
def md_list(folder: str) -> list[dict[str, str]]:
    out = []
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            if not name.endswith(".md") or name.startswith("_"):
                continue
            title, state = name, ""
            for line in open(os.path.join(folder, name), encoding="utf-8", errors="replace"):
                if line.startswith("# ") and title == name:
                    title = line[2:].strip()
                m = re.match(r"\*\*Durum:\*\*\s*(.+)", line.strip())
                if m:
                    state = m.group(1).strip()
                    break
            out.append({"ad": name, "baslik": title, "durum": state})
    return out


def report_kind(name: str) -> str:
    if name.startswith("x-taslak-"):
        return "taslak"
    if name.startswith("x-"):
        return "x"
    if name.startswith("derin-"):
        return "derin"
    if re.match(r"\d{4}-\d{2}-\d{2}(-puan2)?(-elle-\d{4})?\.md$", name):
        return "radar"
    if re.search(r"(mudur|KARAR|arastirma|rakip)", name):
        return "arastirma"
    return "diger"


def reports() -> list[dict[str, Any]]:
    out = []
    folder = dpath("raporlar")
    kept = read_json(os.path.join(folder, "_turler.json"), {})  # a folder import keeps the old desk's report kinds
    if os.path.isdir(folder):
        for name in os.listdir(folder):
            if not name.endswith(".md"):
                continue
            path = os.path.join(folder, name)
            mt = os.path.getmtime(path)
            m = re.search(r"(\d{4}-\d{2}-\d{2})", name)
            title = ""
            for line in open(path, encoding="utf-8", errors="replace").read(1500).splitlines():
                if line.startswith("# "):
                    title = re.sub(r"[*_`]", "", line[2:]).strip()[:110]
                    break
            out.append(
                {
                    "ad": name,
                    "tur": kept.get(name) or report_kind(name),
                    "tarih": m.group(1) if m else time.strftime("%Y-%m-%d", time.localtime(mt)),
                    "baslik": (radar_dil.cevir(title, lang()) if radar_dil and title else title)
                    or name[:-3].replace("-", " "),
                    "degisti": mt,
                }
            )
    return sorted(out, key=lambda r: (r["tarih"], r["degisti"]), reverse=True)


def desktop_ticket(given: str) -> bool:
    """One use, two minutes, signed by this desk's window key (kimlik.ticket_ok). No file: a ticket an agent writes into
    the data folder is nobody's (Tur 2a, P15)."""
    with LOCK:
        return kimlik.ticket_ok(PENCERE, given, USED_TICKETS)


ELLE = False  # the window key was made by window_link (a desk started by hand), not by the app


# the window's ticket answer: the cookie is set, then the desk's own page moves on to /v2 (no ticket left in history)
TICKET_PAGE = (
    '<!doctype html><meta charset="utf-8"><meta name="color-scheme" content="light dark">'
    '<meta http-equiv="refresh" content="0;url=/v2"><title>Ellipix</title>'
    '<script>location.replace("/v2"+location.hash)</script>'  # a link to a page keeps its page
)


def web_stamp() -> str:
    """One ?v= for every page file, from their content: files loaded later carry the core's stamp (cekirdek.js vSurum),
    and a package can hold new content under an old file time; either way a year-long cache kept the old file."""
    h = hashlib.sha256()
    for folder in (WEB, os.path.join(WEB, "bolumler")):
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
            if name.endswith((".js", ".css")):
                with open(os.path.join(folder, name), "rb") as f:
                    h.update(name.encode() + b"\0" + f.read())
    return h.hexdigest()[:16]


def window_only_page() -> str:
    """The desk opened without the window's ticket (a typed address, a tab): a sentence and the way back, no desk."""
    # a desk started by hand has no app window: say how to get a new link there (Tur 11 audit H9)
    keys = ("pencere_elle_baslik", "pencere_elle_metin") if ELLE else ("pencere_baslik", "pencere_metin")
    msg = {k: html_escape(t(k)) for k in (*keys, "pencere_dugme")}
    msg["pencere_baslik"], msg["pencere_metin"] = msg[keys[0]], msg[keys[1]]
    return (
        f'<!doctype html><html lang="{lang()}"><meta charset="utf-8"><meta name="color-scheme" content="light dark">'
        '<meta name="viewport" content="width=device-width">'
        f'<title>Ellipix</title><body style="font:16px system-ui;max-width:32rem;margin:15vh auto;padding:0 16px">'
        f'<h1 style="font-size:1.4rem">{msg["pencere_baslik"]}</h1><p>{msg["pencere_metin"]}</p>'
        f'<p id="ac" hidden><a href="http://tauri.localhost/index.html">{msg["pencere_dugme"]}</a></p>'
        "<script>if(window.ELLIPIX_MASAUSTU)document.getElementById('ac').hidden=false</script></body></html>"
    )


def documents() -> dict[str, list[str]]:
    d = load("belgeler", {})
    out = {k: v for k, v in d.items() if not k.startswith("_") and isinstance(v, list) and len(v) == 2}
    if not CFG["live"]:  # notes a folder import brought in that no other screen shows (importer.documents)
        for k, v in read_json(dpath("belgeler", "_aktarilan.json"), {}).items():
            name = str(v.get("ad") or (out.get(k) or [k])[0])
            if v.get("kaynak"):
                name += f" ({v['kaynak']})"
            out[k] = [name, str(v.get("yol", "")), "veri"]
    return out


def document_file(k: str, v: list[str]) -> str:
    """Where a listed document's text is: an imported note by its data-folder path, else belgeler/<key>.md."""
    if len(v) == 3:
        return dpath(*[p for p in v[1].split("/") if p not in ("", ".", "..")])
    return dpath("belgeler", k + ".md")


def ledger_lines() -> list[str]:
    """The change ledger: the folder's, plus this computer's lines of "keep here" projects (#441)."""
    here = kept_here()
    paths = [
        dpath("veri", "degisiklikler.jsonl"),
        *([os.path.join(here.kasa.root, "degisiklikler.jsonl")] if here else []),
    ]
    out: list[str] = []
    for path in paths:
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="replace") as f:
                out += f.readlines()
    return out


def changes() -> list[dict[str, Any]]:
    rows = []
    limit = time.strftime("%Y-%m-%d", time.localtime(time.time() - 30 * 86400))
    for line in ledger_lines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if str(r.get("zaman", "")) >= limit:
            rows.append({**r, "tur": gecmis.tur(r), "onemli": gecmis.onemli(r)})
    rows.sort(key=lambda r: str(r.get("zaman", "")), reverse=True)
    return rows[:400]


def important_changes(projects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """#129: only the changes that matter (pano_core/gecmis.onemli: direction changed or the person is needed, and
    someone else did it), last 14 days, each with its project; the desk marks what is new since the person looked."""
    limit = time.strftime("%Y-%m-%d", time.localtime(time.time() - 14 * 86400))
    names = {p.get("id"): p.get("ad", "") for p in projects if isinstance(p, dict)}
    card_project = {k.get("id"): k.get("proje") for k in load("kartlar", []) if isinstance(k, dict)}
    out = []
    for line in ledger_lines()[-4000:]:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not isinstance(r, dict) or str(r.get("zaman") or r.get("tarih") or "") < limit or not gecmis.onemli(r):
            continue
        row = gecmis.satir(r, "defter" if "zaman" in r else "is")
        pid = row.get("proje") or card_project.get(r.get("ref")) or (r.get("ref") if r.get("ref") in names else "")
        row.update(proje=pid, proje_ad=names.get(pid, "") or str(r.get("ad") or ""))
        out.append(row)
    out.sort(key=lambda r: str(r["zaman"]), reverse=True)
    return out[:50]


DERIVED: dict[str, Any] = {"t": 0.0, "d": None}


def derived() -> dict[str, Any]:
    api = CFG.get("api") or ""
    if api.startswith(("http://127.0.0.1:", "http://localhost:")):
        if DERIVED["d"] is None or time.time() - DERIVED["t"] > 120:
            try:  # read-only GET, the same request an open Pano tab makes every 30 s
                with urllib.request.urlopen(api.rstrip("/") + "/api/veri", timeout=30) as r:  # noqa: S310 - loopback only
                    DERIVED["d"] = json.load(r)
            except (OSError, ValueError):
                DERIVED["d"] = DERIVED["d"] or {}
            DERIVED["t"] = time.time()
        return DERIVED["d"] or {}
    return read_json(dpath("hesap.json"), {})


def agent_reads(messages: list[Any]) -> bool | None:
    """Own install: has an agent app ever read the person's messages (or reached Ellipix at all)? The screens then
    say honestly when nobody reads yet (hata avi Y2/Y3). None where the desk has no such signal (web, sample)."""
    if CFG["kind"] not in ("yerel", "local") or CFG["live"]:
        return None
    if any(isinstance(m, dict) and m.get("okundu") for m in messages):
        return True
    from yerel import ajan_bagla  # noqa: PLC0415 - local install only

    return bool(ajan_bagla._contacts())  # the MCP server notes each agent app's last contact


def agent_recent(minutes: int = 15) -> str:
    """Own install: the agent that reached Ellipix lately, whoever connected it (the MCP server notes each call), also
    one that came with its own key. '' when nobody did; a bad date only makes it say nobody."""
    if CFG["kind"] not in ("yerel", "local") or CFG["live"]:
        return ""
    from yerel import ajan_bagla  # noqa: PLC0415 - local install only

    latest = max(((str(v), str(k)) for k, v in ajan_bagla._contacts().items()), default=("", ""))
    try:
        when = datetime.fromisoformat(latest[0].replace("Z", "+00:00"))
    except ValueError:
        return ""
    return kart.temas_adi(latest[1]) if (datetime.now(when.tzinfo) - when).total_seconds() < minutes * 60 else ""


def all_data() -> dict[str, Any]:
    d: dict[str, Any] = {name: load(name, []) for name in LISTS}
    d.update({name: load(name, {}) for name in OBJECTS})
    calc = derived()  # radar finds, routines, topics ...: live from the running Pano, else captured with the copy
    for key, empty in (
        ("takvim", {}),
        ("radar_tarama", {}),
        ("metrikler", []),
        ("bekci_gecikti", 0),
        ("denetim", {}),
        ("uygula", {"istekler": []}),
        ("bekleyen_degisiklik", []),
        ("gundem", {"liste": [], "hata": []}),
        ("rutinler", []),
        ("tarama_bekci", None),
        ("konular", {}),
        ("radar_onemli", {}),
        ("takili", []),
        ("nabiz", []),
        ("kural", {}),
        ("karar_izi", []),
        ("nobetci", {}),
        ("telegram_tercih", {}),
    ):
        d[key] = calc.get(key, empty)
    if radar_mount:  # WS-9: Radar views computed from the data folder's own files (local install, imported folder)
        d.update(radar_mount.views(CFG))
    d["own_desk"] = own_desk()  # Radar > Routines and Quick scan run here
    if own_desk():  # the person's own routines; old imported ones are offered paused (yerel/routines.py)
        from yerel import routines  # noqa: PLC0415 - own install only

        sched = ROUTINES.sched if ROUTINES else None
        d["rutinler"] = routines.view(load(routines.NAME, []), d.get("rutinler") or [], lang(), sched)
    d["raporlar"] = reports()
    cards_ = load("kartlar", [])  # the project list counts what the board shows; "did it work?" cards wait for time
    d["ajan_temas"] = agent_recent()
    by_card = {k.get("id"): k for k in cards_ if isinstance(k, dict)}
    names = {p.get("id"): p.get("ad") for p in d.get("projeler") or []}
    for s in d.get("sorular") or []:  # an agent's question on a card: Today names the job and opens it
        c = by_card.get(s.get("is")) if isinstance(s, dict) else None
        if c:
            s.update(proje=c.get("proje"), proje_ad=names.get(c.get("proje"), ""), kart=c.get("id"))
    for p in d.get("projeler") or []:
        rows = [
            k
            for k in cards_
            if isinstance(k, dict)
            and k.get("proje") == p.get("id")
            and k.get("durum") != "arsiv"
            and not k.get("olcum")
        ]
        if rows:
            nxt = next((k for k in rows if k.get("durum") == "hazir"), None)
            p["kart_ozet"] = {"toplam": len(rows), "bitti": sum(k.get("durum") == "bitti" for k in rows)}
            kabul = [
                {"id": k.get("id"), "baslik": k.get("baslik", "")} for k in rows if k.get("durum") == "kabul_bekliyor"
            ]
            if kabul:  # Today lists these first: a delivery waits for the person's yes
                p["kart_ozet"]["kabul"] = kabul
            # Y8: the person's own cards of this job; one holds up the work while the job has anything else open
            acik = [k for k in rows if k.get("durum") not in ("bitti", "arsiv")]
            p["kart_ozet"]["kisi"] = [
                {
                    "id": k.get("id"),
                    "baslik": k.get("baslik", ""),
                    "durdurur": any(o.get("kim") != "sahip" for o in acik),
                }
                for k in rows
                if k.get("kim") == "sahip" and k.get("durum") in ("hazir", "calisiyor", "takildi")
            ]
            p["kart_ozet"]["son"] = max(
                (
                    str(x)
                    for k in rows
                    for x in ((k.get("kira") or {}).get("tarih"), (k.get("teslim") or {}).get("tarih"))
                    if x
                ),
                default="",
            )  # Y8: the job someone is at work on now comes before an older one
            # Y16
            p["kart_ozet"]["kabul_tarih"] = [
                str((k.get("muhur") or {}).get("tarih") or "") for k in rows if k.get("muhur")
            ]
            if nxt:
                p["kart_ozet"]["sira"] = {
                    "baslik": nxt.get("baslik", ""),
                    "kim": "sen" if nxt.get("kim") == "sahip" else "ajan",
                }
    if STORE is not None:  # Today's one list: the same rows the office counts (agent_panel)
        d["bekleyen_tarif"] = agent_panel.waiting_recipes(STORE)
        d["dosya_kararlari"] = [
            {"id": c.get("id"), "file": c.get("file")} for c in agent_panel.file_lock.conflicts(STORE)
        ]
    if radar_dil:  # #367: suggestions carry both languages; old one-language records get it on reading, file unchanged
        d["oneriler"] = [radar_dil.oneri_metni(o) if isinstance(o, dict) else o for o in d.get("oneriler") or []]
    d["belgeler"] = [
        {"k": k, "ad": v[0], "var": os.path.isfile(str(v[1]) if CFG["live"] else document_file(k, v))}
        for k, v in documents().items()
    ]
    d["kararlar"] = md_list(dpath("bilgi", "kararlar"))
    d["dersler"] = md_list(dpath("bilgi", "dersler"))
    d["hizli"] = load("hizli_tarama", [])[-60:]
    d["planlar"] = load("planlar", [])[-40:]
    d["degisiklikler"] = changes() or calc.get("degisiklikler", [])
    d["onemli_degisiklik"] = important_changes(d.get("projeler") or [])
    d["ajan_okuyan"] = agent_reads(d.get("mesajlar") or [])
    d["surum"] = int(os.path.getmtime(os.path.join(WEB, "index.html")))
    d["_surumler"] = versions_now()
    d["simdi"] = now()
    return d


# ---------------------------------------------------------------- flow view (/api/v2/akis), port of the Pano rules
STUCK_DAYS, HOLD_DAYS, AGENT_MAX = 2, 7, 3
CLOSED = ("arsiv", "tuttu", "tutmadi")
IDLE = ("durduruldu", "sirada", "fikir")
DECISION_RE = re.compile(r"^\s*KARAR|karar ver|\bse\u00e7\b|\bsec\b|\?\s*$", re.I)
LATER_RE = re.compile(
    r"\b(sonra|daha sonra|\u015fimdilik|simdilik|bekle|beklet|ileride|sonraya|yar\u0131n|yarin|haftaya|later|wait)\b",
    re.I,
)
NO_RE = re.compile(
    r"^\s*(hay\u0131r|hayir|yok|iptal|istemiyorum|vazge\u00e7|vazgec|gerek yok|olmas\u0131n|olmasin|no)\b", re.I
)


def birth_ms(a: dict[str, Any]) -> float | None:
    if a.get("olusturma"):
        try:
            return datetime.fromisoformat(a["olusturma"]).timestamp() * 1000
        except ValueError:
            pass
    m = re.match(r"a(\d{13})", str(a.get("id", "")))
    return int(m.group(1)) if m else None


def age(p: dict[str, Any], a: dict[str, Any]) -> float | None:
    b = birth_ms(a)
    if b is not None:
        return round((time.time() * 1000 - b) / 864e5, 1)
    if p.get("baslangic"):
        try:
            return round((time.time() - datetime.fromisoformat(str(p["baslangic"])[:10]).timestamp()) / 86400, 1)
        except ValueError:
            return None
    return None


def is_open(a: dict[str, Any]) -> bool:
    return not a.get("yapildi") and a.get("durum") not in ("atlandi", "bekletildi", "iptal")


def row(p: dict[str, Any], a: dict[str, Any]) -> dict[str, Any]:
    return {
        "p": p["id"],
        "pad": p.get("ad", ""),
        "id": a.get("id"),
        "metin": a.get("metin", ""),
        "kim": a.get("kim", "claude"),
        "yas": age(p, a),
        "secenekler": a.get("secenekler") or [],
        "karar": bool(a.get("secenekler")) or bool(DECISION_RE.search(str(a.get("metin", "")))),
        "sure": a.get("sure", ""),
        "usta": a.get("usta") or {},
        "etki": a.get("etki") or {},
        "cevap": a.get("cevap", ""),
        "bekletme": a.get("bekletme_tarih", ""),
        "not_say": len(a.get("notlar") or []),
        "kaynak": a.get("kaynak", ""),
        "rehber": a.get("rehber") or None,
    }


def flow(projects: list[dict[str, Any]], cards: list[dict[str, Any]]) -> dict[str, Any]:
    mine: list[dict[str, Any]] = []
    agent: list[dict[str, Any]] = []
    stuck: list[dict[str, Any]] = []
    held: list[dict[str, Any]] = []
    recent: list[dict[str, Any]] = []
    rows = []
    for p in projects:
        st = p.get("durum")
        moving = st not in CLOSED and st not in IDLE and not p.get("bekletme")
        line = {
            "id": p["id"],
            "ad": p.get("ad", ""),
            "durum": st,
            "bekletme": bool(p.get("bekletme")),
            "gelen": p["id"] == "p-gelen",
            "sen": 0,
            "usta": 0,
            "takilan": 0,
            "onay": sum(
                1 for o in cards if o.get("proje") == p["id"] and o.get("durum") == "bekliyor" and not o.get("test")
            ),
            "neden": (p.get("durdurma") or {}).get("neden", "") or p.get("sonuc_notu", ""),
        }
        for a in p.get("adimlar") or []:
            u = a.get("usta") or {}
            if a.get("yapildi") and u.get("durum") in ("sirada", "alindi") and moving:
                agent.append(row(p, a))
            elif a.get("durum") == "bekletildi" and st not in CLOSED:
                held.append({**row(p, a), "neden": t("you_held")})
            if a.get("etki") and a.get("cevap_tarih"):
                recent.append({**row(p, a), "tarih": a["cevap_tarih"]})
        if moving:
            for a in p.get("adimlar") or []:
                if not is_open(a):
                    continue
                r = row(p, a)
                if a.get("kim") == "sen":
                    mine.append(r)
                    line["sen"] += 1
                elif r["usta"].get("durum") in ("sirada", "alindi"):
                    agent.append(r)
                    line["usta"] += 1
                elif r["yas"] is None or r["yas"] >= STUCK_DAYS:
                    if r["yas"] is not None and r["yas"] >= HOLD_DAYS:
                        held.append({**r, "neden": t("stale", n=int(r["yas"]))})
                    else:
                        stuck.append(r)
                    line["takilan"] += 1
                else:
                    line["usta"] += 1
        rows.append(line)
    agent.sort(key=lambda r: (0 if r["usta"].get("durum") == "alindi" else 1, r["usta"].get("tarih", "")))
    mine.sort(key=lambda r: (0 if r["karar"] else 1, -(r["yas"] or 0)))
    stuck.sort(key=lambda r: -(r["yas"] if r["yas"] is not None else 99))
    recent.sort(key=lambda r: r["tarih"], reverse=True)
    waiting = [
        {"id": o["id"], "p": o.get("proje"), "baslik": o.get("baslik", ""), "neden": o.get("neden", "")}
        for o in cards
        if o.get("durum") == "bekliyor" and not o.get("test")
    ]
    return {
        "sende": mine,
        "onay": waiting,
        "usta": agent,
        "usta_simdi": [r for r in agent if r["usta"].get("durum") == "alindi"][:AGENT_MAX],
        "takilan": stuck,
        "bekletilen": held,
        "son_kararlar": recent[:5],
        "projeler": rows,
        "plan_sende": plan_needs_you(),
        "kural": {"takilan_gun": STUCK_DAYS, "beklet_gun": HOLD_DAYS, "usta_en_cok": AGENT_MAX},
    }


def plan_needs_you() -> list[dict[str, Any]]:
    """Plans waiting for the owner's answers + the next owner-made material of an opened plan (one row per plan)."""
    out: list[dict[str, Any]] = []
    for x in load("planlar", []):
        if x.get("durum") == "soru":
            text = t("plan_soru", title=str(x.get("baslik", ""))[:70], n=len(x.get("sorular") or []))
            out.append({"plan": x["id"], "tur": "soru", "metin": text, "rehber": json.loads(t("plan_soru_rehber"))})
        elif x.get("durum") == "acildi":
            done = x.get("malzeme_durum") or {}
            card = ((x.get("surumler") or [{}])[-1] or {}).get("kart") or {}
            left = [
                m
                for m in card.get("malzeme") or []
                if m.get("kim") == "SEN" and (done.get(m.get("id")) or {}).get("durum") not in ("yapildi", "atla")
            ]
            if left:
                m = left[0]
                what = f"{m.get('id', '')} {str(m.get('ne', ''))[:60]} ({m.get('arac', '')})"
                text = t("plan_uret", title=str(x.get("baslik", ""))[:50], n=len(left), next=what)
                out.append(
                    {
                        "plan": x["id"],
                        "tur": "uret",
                        "mid": m.get("id"),
                        "kalan": len(left),
                        "metin": text,
                        "rehber": m.get("rehber"),
                    }
                )
    return out


def decision_effect(p: dict[str, Any], a: dict[str, Any], answer: Any) -> str:
    stamp = now()
    c = str(answer or "").strip()
    if not c:
        a.update(yapildi=False, tarih="", cevap="")
        a.pop("usta", None)
        a.pop("etki", None)
        if a.get("durum") == "bekletildi":
            a.pop("durum", None)
        return t("e_undo")
    a.update(cevap=c[:2000], cevap_tarih=stamp, claude_okudu=False)
    if LATER_RE.search(c) and not NO_RE.search(c):
        a.update(yapildi=False, tarih="", durum="bekletildi", bekletme_tarih=stamp)
        a.pop("usta", None)
        effect = t("e_later")
    elif NO_RE.search(c):
        a.update(yapildi=True, tarih=stamp[:10], zaman=stamp)
        a.pop("usta", None)
        effect = t("e_no")
    else:
        a.update(yapildi=True, tarih=stamp[:10], zaman=stamp)
        a["usta"] = {"durum": "sirada", "tarih": stamp, "neden": "sahibinin karari"}
        if a.get("durum") == "bekletildi":
            a.pop("durum", None)
        effect = t("e_yes")
    a["etki"] = {"tarih": stamp, "metin": effect}
    p["guncelleme"] = stamp
    return effect


# ---------------------------------------------------------------- project page (/api/v2/proje), files are not copied
STAGES = 10
STAGE_WHO = {1: "sen", 2: "ajan", 3: "sen", 4: "ajan", 5: "ajan", 6: "ajan", 7: "ajan", 8: "sen", 9: "sen", 10: "ajan"}
OWNER_GATE = {1, 3, 4, 5, 8}


def project_jobs(pid: str, p: dict[str, Any]) -> list[dict[str, Any]]:
    jobs = (load("akis_v2", {}).get(pid) or {}).get("isler") or []
    return jobs or [
        {"id": "ana", "ad": p.get("ad", ""), "klasorler": [""], "anahtar": [], "asama": int(p.get("asama") or 1)}
    ]


folder_key = medya.folder_key  # one rule for a project's folder name (T17: pano_core.kosu used the raw id)


def cards() -> list[dict[str, Any]]:
    return load("onaylar_v2", [])


def project_page(pid: str, projects: list[dict[str, Any]]) -> dict[str, Any]:
    p = next((x for x in projects if x.get("id") == pid), None)
    if not p:
        raise KeyError(pid)
    jobs = []
    files = medya.assets_in(project_dir(pid))
    for j in project_jobs(pid, p):
        cur = max(1, min(STAGES, int(j.get("asama") or 1)))
        explicit = {int(n): v for n, v in (j.get("cikti") or {}).items()}
        stages = []
        for n in range(1, STAGES + 1) if j.get("akis", True) is not False else ():
            out: list[dict[str, Any]] = []
            for c in explicit.get(n, []):
                c = str(c)
                if c.startswith("link:"):
                    out.append({"t": "link", "url": c[5:]})
                elif c.startswith("rapor:") and os.path.isfile(dpath("raporlar", os.path.basename(c[6:]))):
                    out.append({"rapor": os.path.basename(c[6:]), "t": "rapor"})
                else:
                    out += [dict(x) for x in files if x["p"] == c]
            seen = {x.get("p") for x in out}
            out += [x for x in medya.stage_outputs(j, files, n) if x["p"] not in seen]
            if n == 2 and not explicit.get(2):
                out += [
                    {"rapor": os.path.basename(r), "t": "rapor"}
                    for r in p.get("raporlar") or []
                    if os.path.isfile(dpath("raporlar", os.path.basename(str(r))))
                ][:8]
            if n == 9 and j.get("sonuc"):
                out = [{"t": "sonuc", "metin": j["sonuc"]}, *out]
            state = "sirada" if n > cur else "simdi" if n == cur else ("bitti" if out else "cikti_yok")
            who = (j.get("kim") or {}).get(str(n)) or STAGE_WHO[n]
            stages.append(
                {"n": n, "kim": who, "kapi": n in OWNER_GATE, "durum": state, "cikti": out[:6], "cikti_say": len(out)}
            )
        jobs.append(
            {
                "id": j["id"],
                "ad": j.get("ad", ""),
                "alt": j.get("alt", ""),
                "asama": cur,
                "durum": j.get("durum", ""),
                "klasor": (j.get("klasorler") or [""])[0],
                "asamalar": stages,
                "varlik_say": sum(1 for x in files if medya.job_of(x["p"], project_jobs(pid, p)) == j["id"]),
            }
        )
    steps = []
    for a in p.get("adimlar") or []:
        text = str(a.get("metin", ""))
        state = (
            "yapildi"
            if a.get("yapildi")
            else "atlandi"
            if a.get("durum") == "atlandi"
            else "karar"
            if text.upper().startswith("KARAR")
            else "bekliyor"
        )
        steps.append(
            {
                "id": a.get("id"),
                "metin": text,
                "kim": a.get("kim", "claude"),
                "durum": state,
                "tarih": a.get("tarih") or str(a.get("zaman", ""))[:10],
                "cevap": a.get("cevap", ""),
                "is": "",
                "dosyalar": [],
                "not_say": len(a.get("notlar") or []),
            }
        )
    keys = ("id", "ad", "amac", "his", "durum", "asama", "olcut", "baslangic", "depo", "raporlar", "oncelik")
    from pano_core.tuval import card_lane  # noqa: PLC0415 - the canvas module is mounted later

    # the work-engine cards (a plan's real state): the stage strip and "next step" follow them, not the old 1-10 stage
    plan_cards = [
        {
            "id": k["id"],
            "baslik": str(k.get("baslik", ""))[:300],
            "durum": k.get("durum"),
            "kim": k.get("kim"),
            "sutun": card_lane(k),
            "olcum": bool(k.get("olcum")),
        }
        for k in load("kartlar", [])
        if isinstance(k, dict) and k.get("proje") == pid and k.get("id") and k.get("durum") not in ("arsiv", None)
    ]
    return {
        "kartlar": plan_cards,
        "proje": {k: p.get(k) for k in keys},
        "klasor": folder_key(pid),
        "klasor_var": os.path.isdir(project_dir(pid)),
        # pictures and clips left outside the incoming folder (the page lists them with "Open folder"; nothing is moved)
        "outside_incoming": kart.outside_incoming(project_dir(pid)),
        "isler": jobs,
        "adimlar": steps,
        "onaylar": [
            o for o in cards() if o.get("proje") == pid and not (o.get("test") and o.get("durum") != "bekliyor")
        ],
        "varlik_sayac": {k: sum(1 for x in files if x["t"] == k) for k in {x["t"] for x in files}},
        "flow_defined": bool((load("akis_v2", {}).get(pid) or {}).get("isler")),
    }


def canvas_data(pid: str) -> dict[str, Any]:
    """Small project payload for the work-flow canvas (tuval.html)."""
    projects = load("projeler", [])
    p = next((x for x in projects if x.get("id") == pid), None)
    if not p:
        raise KeyError(pid)
    keep = ("id", "metin", "kim", "yapildi", "durum", "secenekler", "cevap", "tarih", "kaynak")
    steps = [{k: a.get(k) for k in keep if k in a} for a in p.get("adimlar") or []]
    return {
        "id": p["id"],
        "ad": p.get("ad", ""),
        "amac": p.get("amac", ""),
        "durum": p.get("durum", ""),
        "adimlar": steps,
    }


# ---------------------------------------------------------------- writes (data copy only)
def find(lst: str, ident: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if lst not in WRITABLE:
        raise ValueError(t("bad_list"))
    data = load_w(lst)
    for o in data:
        if o.get("id") == ident:
            return data, o
    raise KeyError(ident)


queued, pull_queue, WIP_LIMIT = kurallar.queued, kurallar.pull_queue, kurallar.WIP_LIMIT


def owner_note(p: dict[str, Any], text: str, kind: str = "") -> None:
    note = {"tarih": now(), "yazan": "sen", "metin": text, "ekler": [], "okundu": False, "oncelikli": True}
    if kind:
        note["tur"] = kind
    p.setdefault("notlar", []).append(note)


def w_save(req: dict[str, Any]) -> dict[str, Any]:
    if req["liste"] == "projeler" and "yalniz_burada" in (req.get("alanlar") or {}):
        # #441 audit L5: the switch moves a project's content, so it is decided only on the version the page saw
        if (getattr(REQ, "client", None) or {}).get("projeler") is None:
            raise VersionConflict("projeler")
    data, o = find(req["liste"], req["id"])
    before, prio = o.get("durum"), o.get("oncelik")
    o.update({k: v for k, v in (req.get("alanlar") or {}).items() if k in ALLOWED_FIELDS})
    if "hassas" in o:  # #372 B24: one switch per project; only local models then (pano_core/baglantilar)
        o["hassas"] = o.get("hassas") is True
    if "yalniz_burada" in o:  # #441: optional, off by default; the store moves the content (yerel/yalniz_burada)
        o["yalniz_burada"] = o.get("yalniz_burada") is True
    if req["liste"] == "depo" and o.get("durum") == "deneniyor" and before != "deneniyor":
        o.setdefault("deneme_baslangic", now()[:10])
    if req["liste"] == "projeler":
        pull_queue(data)
    save(req["liste"], data)
    if o.get("durum") != before:  # the history screen shows old -> new (#413 item 7)
        log_change(req["liste"], o, "durum", "", before, o.get("durum"))
    elif o.get("oncelik") != prio:
        log_change(req["liste"], o, "oncelik", "", prio, o.get("oncelik"))
    else:
        log_change(req["liste"], o, "alan")
    closed = o.get("durum") in ders_devri.KAPALI and before not in ders_devri.KAPALI
    if req["liste"] == "projeler" and closed and not CFG["live"]:
        ders_devri.yaz(dpath, o, lang())  # #142/#383: the closed project's lessons are kept for the next similar job
    return {"ok": True}


def w_note(req: dict[str, Any]) -> dict[str, Any]:
    data, o = find(req["liste"], req["id"])
    text = str(req.get("metin", "")).strip()[:5000]
    att = save_attachments(req.get("ekler"), o)
    if not text and not att:
        raise ValueError(t("empty"))
    o.setdefault("notlar", []).append({"tarih": now(), "yazan": author(), "metin": text, "ekler": att, "okundu": False})
    save(req["liste"], data)
    return {"ok": True}


def w_message(req: dict[str, Any]) -> dict[str, Any]:
    text = str(req.get("metin", "")).strip()[:10000]
    att = save_attachments(req.get("ekler"))
    if not text and not att:
        raise ValueError(t("empty"))
    data = load_w("mesajlar")
    msg = {"id": new_id("m"), "tarih": now(), "yazan": author(), "metin": text, "ekler": att}
    msg.update(etiket=str(req.get("etiket", ""))[:30], okundu=False, yanitlar=[])
    if req.get("proje"):  # the project thread it was written in (Tur 22, finding 5)
        msg["proje"] = str(req["proje"])[:80]
    data.append(msg)
    save("mesajlar", data)
    return {"ok": True}


def w_capture(req: dict[str, Any]) -> dict[str, Any]:
    text = str(req.get("metin", "")).strip()[:3000]
    if not text:
        raise ValueError(t("empty"))
    data = load_w("inbox")
    data.append({"id": new_id("y"), "tarih": now(), "metin": text, "durum": "bekliyor", "yazan": author()})
    save("inbox", data)
    return {"ok": True}


ACCENTS = ("turkuaz", "mor", "turuncu", "pembe", "mavi")  # the mascot colour = the one accent (#283)
AVATAR_PARTS: dict[str, tuple[Any, ...]] = {  # the same lists as web/karakter.js PARCA
    "sekil": ("yuvarlak", "yumusak", "oval", "genis"),
    "sac": ("kisa", "dalgali", "topuz", "kulaklik", "bere", "gozluk"),
    "ifade": ("gulumse", "kahkaha", "kirp", "sakin"),
    "renk": ("p-6", "p-4", "p-7", "p-8", "p-5", "p-2"),
    "ten": (0, 1, 2, 3, 4),
    "sacR": ("koyu", "kestane", "bal", "siyah"),
}
PHOTO_RE = re.compile(r"data:image/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+")


def profile_clean(p: Any) -> dict[str, Any]:
    """Only known avatar parts, a short name and a small image photo pass; anything else is refused."""
    if not isinstance(p, dict):
        raise ValueError("profil")
    look = p.get("avatar") or {}
    if not isinstance(look, dict):
        raise ValueError("profil")
    out: dict[str, Any] = {"avatar": {k: v for k, v in look.items() if k in AVATAR_PARTS and v in AVATAR_PARTS[k]}}
    if len(out["avatar"]) != len(look):
        raise ValueError("profil")
    if p.get("ad"):
        out["ad"] = str(p["ad"]).strip()[:40]
    if p.get("rol"):  # #302: the person's work role (a ready one or one the admin added)
        out["rol"] = str(p["rol"]).strip()[:40]
    photo = str(p.get("foto") or "")
    if photo:
        if len(photo) > 300_000 or not PHOTO_RE.fullmatch(photo):
            raise ValueError("foto")
        out["foto"] = photo
    return out


def w_settings(req: dict[str, Any]) -> dict[str, Any]:
    # the whole file, not only the keys settings() shows: a language change used to drop the rules, flags, colour, pins
    d = {**load("ayarlar_v2", {}), **settings()}
    if "dil" in req:
        if req["dil"] not in ("en", "tr"):
            raise ValueError("dil")
        d["dil"] = req["dil"]
    if "tema" in req:
        if req["tema"] not in ("gece", "gunduz"):
            raise ValueError("tema")
        d["tema"] = req["tema"]
    if "ajan" in req:
        aj = req["ajan"] or {}
        kind = str(aj.get("tur", ""))
        if kind and kind not in AGENT_KINDS:
            raise ValueError("ajan")
        names = aj.get("adlar") if isinstance(aj.get("adlar"), dict) else {}
        d["ajan"] = {
            "ad": str(aj.get("ad", "")).strip()[:24],
            "tur": kind,
            "model": str(aj.get("model", "")).strip()[:60],
            "adlar": {k: str(v).strip()[:24] for k, v in names.items() if k in ("en", "tr") and str(v).strip()},
        }
    if "bolumler" in req:
        d["bolumler"] = [b for b in req["bolumler"] if b in SECTIONS][:9] or SETTINGS_DEFAULT["bolumler"]
    if "siklik" in req:
        freq = ("elle", "gunluk", "haftalik", "sor")
        d["siklik"] = {str(k)[:30]: v for k, v in dict(req["siklik"]).items() if v in freq}
    if "roller" in req:
        d["roller"] = [r for r in req["roller"] if r in ("yonetmen", "editci", "sosyal", "arastirma")] or ["yonetmen"]
    if "kurulum_bitti" in req:
        d["kurulum_bitti"] = bool(req["kurulum_bitti"])
    if "harita" in req:  # Tur 3 PR 7: the canvas mini map, closed until the person opens it
        d["harita"] = bool(req["harita"])
    if "profil" in req:  # sade masa: the person's own mascot (avatar maker) and optional photo, kept on this computer
        d["profil"] = profile_clean(req["profil"])
    if "vurgu" in req:  # sade masa: the mascot colour, the desk's one accent (default turkuaz)
        if req["vurgu"] not in ACCENTS:
            raise ValueError("vurgu")
        d["vurgu"] = req["vurgu"]
    if "sabit_projeler" in req:  # Tur 3 PR 5: pinned in the left menu (at most 5), on the desk
        ids = [str(x)[:80] for x in (req["sabit_projeler"] or []) if isinstance(x, str) and x.strip()]
        if len(dict.fromkeys(ids)) > 5:
            raise ValueError(t("pin_max"))
        d["sabit_projeler"] = list(dict.fromkeys(ids))
    if "is_rolleri" in req:  # #302: the admin's own work roles beside the ready list (the person is the admin here)
        names = [str(x).strip()[:40] for x in (req["is_rolleri"] or []) if isinstance(x, str) and str(x).strip()]
        d["is_rolleri"] = list(dict.fromkeys(names))[:30]
    d["guncelleme"] = now()
    save("ayarlar_v2", d)
    return {"ok": True, "ayar": d}


def w_box(name: str, req: dict[str, Any]) -> dict[str, Any]:
    text = str(req.get("metin", "")).strip()[:3000]
    if not text:
        raise ValueError(t("empty"))
    data = load_w(name)
    item = {"id": new_id("f" if name == "fikirler" else "k"), "tarih": now(), "metin": text, "durum": "bekliyor",
            "yazan": author()}  # fmt: skip
    for k in ("tur", "kaynak_id", "link"):
        if req.get(k):
            item[k] = str(req[k])[:300]
    data.append(item)
    save(name, data)
    return {"ok": True, "id": item["id"]}


USAGE_PATHS = ("/api/v2/kart", "/api/v2/harcama")


def usage_drops(path: str) -> None:
    """Tur 7 item 4: on the person's own desk the Stop hook's token totals reach their cards before a card call."""
    if CFG["kind"] not in ("yerel", "local") or not path.startswith(USAGE_PATHS):
        return
    from yerel import ajan_bagla  # noqa: PLC0415 - local install only

    try:
        ajan_bagla.usage_drops(STORE)
    except Exception as e:  # noqa: BLE001 - a usage note never breaks the card call itself
        print(f"usage note failed: {e}", file=sys.stderr, flush=True)


def w_card_decision(req: dict[str, Any]) -> dict[str, Any]:
    cs = load_w("onaylar_v2")
    o = next((x for x in cs if x.get("id") == req.get("id")), None)
    if not o or o.get("durum") != "bekliyor":
        raise ValueError(t("decided"))
    verdict, note = req.get("karar"), str(req.get("not", "")).strip()[:2000]
    if verdict not in ("onayla", "reddet"):
        raise ValueError("karar")
    if verdict == "reddet" and len(note) < 3:
        raise ValueError(t("need_reject_reason"))
    if req.get("cikar") is not None:  # #386 audit #3: approve a plan without the rows the desk only suggested
        if o.get("eylem") != "plan" or verdict != "onayla" or baglantilar is None:
            raise ValueError("cikar")
        baglantilar.plan_cikar(o, req["cikar"])
    stamp = now()
    o.update(durum="onaylandi" if verdict == "onayla" else "reddedildi", karar_tarih=stamp, karar_notu=note)
    o["karar_veren"] = "sen \u00b7 Ellipix"
    guvenlik.onay_imzala(o)  # #406: only a yes made here carries the vault seal
    if not o.get("test"):
        projects = load_w("projeler")
        p = next((x for x in projects if x.get("id") == o.get("proje")), None)
        if p is not None:
            new = []
            closed = p.get("durum") in ("arsiv", "tuttu", "tutmadi", "durduruldu")
            for i, a in enumerate(
                [] if closed else (o.get("sonra") or {}).get("onay" if verdict == "onayla" else "red") or []
            ):
                step = {
                    "id": "a" + str(int(time.time() * 1000)) + str(i),
                    "metin": f"{a['metin']} \u00b7 \u00ab{o['baslik'][:80]}\u00bb"[:500],
                }
                step.update(
                    kim=a.get("kim", "claude"), yapildi=False, tarih="", olusturma=stamp, kaynak="onay:" + o["id"]
                )
                new.append(step)
            p.setdefault("adimlar", []).extend(new)
            head = t("head_ok" if verdict == "onayla" else "head_no")
            text = t("n_card", head=head, id=o["id"], title=o.get("baslik", "")) + (
                t("n_my_note", note=note) if note else ""
            )
            owner_note(p, text, "onay")
            o["acilan_adimlar"] = [a["id"] for a in new]
            save("projeler", projects)
            log_change("projeler", p, "onay karti")
    save("onaylar_v2", cs)
    return {"ok": True, "kart": o}


def calendar_after(card_id: str) -> None:
    """#99: an approved calendar card writes its block (outside the desk lock: it waits on Google)."""
    try:
        takvim_google.karar_sonrasi(STORE, card_id)
    except Exception as e:  # noqa: BLE001 - the block stays a shadow and the screen shows it; the answer is saved
        print(f"calendar write failed: {type(e).__name__}: {e}", file=sys.stderr, flush=True)


def w_add(req: dict[str, Any]) -> dict[str, Any]:
    lst = req.get("liste")
    a = req.get("alanlar") or {}
    title = (str(a.get("baslik", "")).strip() or str(a.get("ad", "")).strip())[:200]
    if not title:
        raise ValueError("baslik")
    if lst == "incelenecekler":
        lst = "depo"
        a = {
            "ne_icin": a.get("ne", "") or a.get("ne_icin", ""),
            "link": a.get("link", ""),
            "kategori": a.get("kategori", ""),
        }
    if lst not in ("gorevler", "depo", "projeler"):
        raise ValueError(t("bad_list"))
    data = load_w(lst)
    if lst == "gorevler":
        item = {"id": new_id("g"), "baslik": title, "aciklama": str(a.get("aciklama", ""))[:3000]}
        item.update(kategori=str(a.get("kategori", "Genel"))[:30] or "Genel", oncelik=2, yapildi=False, kaynak="sen")
        item["son_tarih"] = str(a.get("son_tarih", ""))[:10]
    elif lst == "depo":
        item = {
            "id": new_id("d"),
            "ad": title,
            "link": str(a.get("link", ""))[:500],
            "ne_icin": str(a.get("ne_icin", ""))[:2000],
        }
        item.update(
            kategori=str(a.get("kategori", ""))[:40] or "Di\u011fer", durum="incelenmedi", yer="", tarih=now()[:10]
        )
        item.update(kaynak="sen", proje="", bolum=str(a.get("bolum", "")) or "genel", etiketler=[])
    else:
        item = {  # the folder reads like the title (owner, Nosferatu run); a taken id or folder gets -2, -3...
            "id": medya.new_project_id(
                title,
                lambda pid: any(x.get("id") == pid for x in data) or os.path.isdir(dpath("projeler", folder_key(pid))),
            ),
            "ad": title,
            "amac": str(a.get("amac", ""))[:2000],
            "his": str(a.get("his", ""))[:300],
        }
        item.update(
            durum="fikir", baslangic=now()[:10], olcut="", raporlar=[], depo=[], adimlar=[], notlar=[], kaynak="sen"
        )
        item.update(sonuc="", sonuc_notu="", sonuc_tarih="")
        home = new_project_home(title)
        if home:  # owner 29 Oct: Documents/Ellipix/<title>; a later rename never moves it
            item["klasor"] = home
    data.append(item)
    save(lst, data)
    log_change(lst, item, "eklendi")
    return {"ok": True, "id": item["id"]}


def w_cleanup(req: dict[str, Any]) -> dict[str, Any]:
    verdict = "onaylandi" if req.get("karar") == "onayla" else "reddedildi"
    ids = set(req.get("ids") or [])
    data = load_w("temizlik")
    for x in data:
        if x.get("id") in ids and x.get("durum") == "oneri":
            x.update(durum=verdict, karar_tarih=now()[:10])
    save("temizlik", data)
    return {"ok": True, "cikti": t("temizlik_kayit") if verdict == "onaylandi" and ids else ""}


def w_proposal(req: dict[str, Any]) -> dict[str, Any]:
    ps = load_w("oneriler")
    o = next((x for x in ps if x.get("id") == req.get("id")), None)
    if not o or o.get("durum") != "bekliyor":
        raise ValueError(t("decided"))
    note = str(req.get("not", "")).strip()[:2000]
    o.update(karar_tarih=now(), karar_notu=note)
    if req.get("karar") == "onayla":
        projects = load_w("projeler")
        pid = new_id("p")
        active = sum(
            1 for p in projects if p.get("durum") == "yapiliyor" and str(p.get("kaynak", "")).startswith("oneri:")
        )
        first = [{"id": new_id("a") + "on", "metin": t("first_step"), "kim": "claude", "yapildi": False}]
        steps = first + [
            {
                "id": new_id("a") + str(i),
                "metin": str(a.get("metin", ""))[:500],
                "kim": a.get("kim", "claude"),
                "yapildi": False,
            }
            for i, a in enumerate(o.get("adimlar") or [])
        ]
        p = {"id": pid, "ad": str(o.get("baslik", ""))[:200], "amac": str(o.get("ne_yapacagiz", ""))[:2000]}
        p.update(his=str(o.get("his", ""))[:300], durum="yapiliyor" if active < WIP_LIMIT else "sirada", asama=4)
        p.update(baslangic=now()[:10], olcut=o.get("olcut", ""), raporlar=o.get("raporlar", []), depo=[], adimlar=steps)
        p.update(sonuc="", sonuc_notu="", sonuc_tarih="", kaynak="oneri:" + o["id"], notlar=[])
        owner_note(p, t("n_approved_job") + (t("n_my_note", note=note) if note else ""))
        projects.append(p)
        save("projeler", projects)
        log_change("projeler", p, "eklendi")
        o.update(durum="onaylandi", proje=pid)
    else:
        o["durum"] = "reddedildi"
    save("oneriler", ps)
    return {"ok": True, "proje": o.get("proje", "")}


def w_link(req: dict[str, Any]) -> dict[str, Any]:
    pv, p = find("projeler", req["proje"])
    dv, d = find("depo", req["depo"])
    if d["ad"] not in p.setdefault("depo", []):
        p["depo"].append(d["ad"])
    owners = [x for x in str(d.get("proje", "")).split(",") if x]
    if p["id"] not in owners:
        owners.append(p["id"])
    d.update(proje=",".join(owners), son_kullanim=now()[:10])
    save("projeler", pv)
    save("depo", dv)
    return {"ok": True}


def w_step(req: dict[str, Any]) -> dict[str, Any]:
    data, p = find("projeler", req["id"])
    steps = p.setdefault("adimlar", [])
    extra: dict[str, Any] = {}
    if req.get("yeni"):
        text = str(req["yeni"]).strip()[:500]
        if not text:
            raise ValueError(t("empty"))
        who = "sen" if req.get("kim") == "sen" else "claude"
        step = {
            "id": "a" + str(int(time.time() * 1000)),
            "metin": text,
            "kim": who,
            "yapildi": False,
            "olusturma": now(),
        }
        if who == "sen" and (req.get("rehber") or not kimlik.is_human(actor())):
            step["rehber"] = kurallar.guide(req.get("rehber"))
        steps.append(step)
    elif req.get("not"):
        a = next(a for a in steps if a.get("id") == req["adim"])
        a.setdefault("notlar", []).append(
            {"tarih": now(), "yazan": "sen", "metin": str(req["not"]).strip()[:3000], "okundu": False}
        )
        save("projeler", data)
        return {"ok": True, "durum": p.get("durum")}
    elif req.get("cevap") is not None:
        a = next(a for a in steps if a.get("id") == req["adim"])
        extra["etki"] = decision_effect(p, a, req["cevap"])
    else:
        a = next(a for a in steps if a.get("id") == req["adim"])
        a["yapildi"] = bool(req.get("yapildi"))
        a["tarih"] = now()[:10] if a["yapildi"] else ""
        a["zaman"] = now() if a["yapildi"] else ""
    done = bool(steps) and all(a.get("yapildi") for a in steps)
    if done and p.get("durum") in ("fikir", "yapiliyor") and p.get("ozel") != "gelen":
        p["durum"] = "sonuc_bekleniyor"
    elif not done and p.get("durum") == "sonuc_bekleniyor" and not req.get("yeni"):
        p["durum"] = "yapiliyor"
    pull_queue(data)
    save("projeler", data)
    step_ = steps[-1] if req.get("yeni") else a
    what = (
        "ad\u0131m eklendi"
        if req.get("yeni")
        else "karar"
        if req.get("cevap") is not None
        else "ad\u0131m yap\u0131ld\u0131"
        if step_.get("yapildi")
        else "ad\u0131m geri al\u0131nd\u0131"
    )
    log_change("projeler", p, what, "", "", str(step_.get("metin", ""))[:200])
    return {"ok": True, "durum": p.get("durum"), **extra}


def archive_stop(p: dict[str, Any], stamp: str) -> None:
    d = p.pop("durdurma", None)
    if d:
        entry = {"tarih": stamp, "tur": "durdurma", "durdurma_tarih": d.get("tarih"), "neden": d.get("neden")}
        entry.update(yazan=d.get("yazan", "sen"), onceki_durum=d.get("onceki_durum"), devam_tarih=stamp)
        p.setdefault("karar_gecmisi", []).append(entry)


def w_project_state(req: dict[str, Any]) -> dict[str, Any]:
    data, p = find("projeler", req["id"])
    op = req.get("islem")
    was, order = p.get("durum"), p.get("sira")
    text = str(req.get("metin", "") or req.get("neden", "")).strip()[:2000]
    stamp = now()
    mine = t("n_my_note", note=text) if text else ""
    if op == "basla":
        if p.get("durum") not in ("fikir", "sirada", "durduruldu"):
            raise ValueError(t("already_started"))
        if p.get("durum") == "durduruldu":
            archive_stop(p, stamp)
        p.update(durum="yapiliyor", oncelik="acil")
        p.pop("bekletme", None)
        owner_note(p, t("n_start") + mine, op)
    elif op == "durdur":
        if len(text) < 3:
            raise ValueError(t("need_reason"))
        if p.get("durum") in ("durduruldu", "arsiv", "tuttu", "tutmadi"):
            raise ValueError(t("already_stopped"))
        p["durdurma"] = {"tarih": stamp, "neden": text, "yazan": "sen", "onceki_durum": p.get("durum")}
        p["durum"] = "durduruldu"
        p.pop("oncelik", None)
        owner_note(p, t("n_stop", why=text), op)
    elif op == "devam":
        if p.get("durum") != "durduruldu":
            raise ValueError(t("not_stopped"))
        before = (p.get("durdurma") or {}).get("onceki_durum") or "yapiliyor"
        archive_stop(p, stamp)
        p["durum"] = before if before not in ("durduruldu", "arsiv") else "yapiliyor"
        owner_note(p, t("n_go", state=p["durum"]) + mine, op)
    elif op == "not":
        if not text:
            raise ValueError(t("empty"))
        owner_note(p, text, op)
    elif op in ("yukari", "asagi"):
        if p.get("durum") != "sirada":
            raise ValueError(t("only_queued"))
        q = queued(data)
        i = q.index(p)
        j = i - 1 if op == "yukari" else i + 1
        if 0 <= j < len(q):
            q[i], q[j] = q[j], q[i]
        for n, x in enumerate(q, 1):
            x["sira"] = n
        owner_note(p, t("n_order", n=p["sira"]), "sira")
    else:
        raise ValueError("islem")
    pull_queue(data)
    save("projeler", data)
    if op in ("yukari", "asagi"):
        log_change("projeler", p, "sira", op, order, p.get("sira"))
    elif op == "not":
        log_change("projeler", p, "not", "", "", text[:200])
    else:  # why: the person's reason when given, else the action (basla = moved up, durdur, devam)
        log_change("projeler", p, "durum", text[:200] or ("acil" if op == "basla" else str(op)), was, p.get("durum"))
    return {"ok": True, "durum": p.get("durum")}


def w_urgent(req: dict[str, Any]) -> dict[str, Any]:
    data = load_w("acil")
    x = next(o for o in data if o.get("id") == req.get("id"))
    text = str(req.get("metin", "")).strip()[:3000]
    if req.get("islem") == "hallettim":
        x["durum"] = "sahibi_halletti"
        text = "HALLETT\u0130M" + (": " + text if text else "")
    if text:
        x.setdefault("notlar", []).append({"tarih": now(), "yazan": "sen", "metin": text, "okundu": False})
    save("acil", data)
    return {"ok": True}


def w_content(req: dict[str, Any]) -> dict[str, Any]:
    data = load_w("icerik")
    x = next((o for o in data if o.get("no") == req.get("no")), None)
    if x is None:
        raise ValueError(t("card_gone"))
    op = req.get("islem")
    if op == "paylastim":
        link = str(req.get("link", "")).strip()
        if not re.search(r"(x|twitter)\.com/[^/]+/status/\d+", link):
            raise ValueError(t("need_x_link"))
        x.update(durum="paylasildi", link=link, paylasim_tarih=now(), paylasim_notu=str(req.get("not", ""))[:800])
    elif op == "denedim":
        x.update(deneyen="sahibi", deneme_tarih=now(), deneme_notu=str(req.get("not", ""))[:800])
    elif op == "yaptim":
        x.update(durum="yapildi", yapildi_tarih=now())
    elif op == "atla":
        why = str(req.get("metin", "")).strip()
        if len(why) < 3:
            raise ValueError(t("need_skip_reason"))
        x.update(durum="atlandi", atla_notu=why[:500], atla_tarih=now())
    save("icerik", data)
    return {"ok": True}


def w_source_edit(req: dict[str, Any]) -> dict[str, Any]:
    """Knowledge > a source card: Edit > Save, archive, merge (the person's own record, no agent needed)."""
    data, o = find("depo", req["id"])
    try:
        duzen.edit_source(data, o, req, now())
    except KeyError:
        return {"ok": False, "hata": t("card_target_none")}
    save("depo", data)
    log_change("depo", o, "alan")
    return {"ok": True}


def w_step_edit(req: dict[str, Any]) -> dict[str, Any]:
    """Projects > a step: edit, order, hold, send to the agent, archive, move to another project."""
    data, p = find("projeler", req["proje"])
    target = next((x for x in data if x.get("id") == req.get("hedef") and x is not p), None)
    duzen.edit_step(p, target, req, now())
    pull_queue(data)
    save("projeler", data)
    log_change("projeler", p, "alan")
    return {"ok": True}


def project_files() -> list[dict[str, Any]]:
    """Knowledge > Files: every open project's folder and what is in it; p opens through /api/v2/dosya."""
    out = []
    for r in load("projeler", []):
        if not isinstance(r, dict) or r.get("durum") == "arsiv":
            continue
        key = folder_key(str(r.get("id")))
        rows = medya.assets_in(project_dir(str(r.get("id"))))[:200]
        files = [{**f, "ad": os.path.basename(f["p"]), "p": key + "/" + f["p"]} for f in rows]
        out.append({"id": r.get("id"), "ad": r.get("ad"), "key": key, "dosyalar": files})
    return out


def w_card_note(req: dict[str, Any]) -> dict[str, Any]:
    data, d = find("depo", req["id"])
    d.setdefault("notlar", []).append(
        {"tarih": now(), "yazan": author(), "metin": str(req.get("metin", "")).strip()[:3000], "okundu": False}
    )
    save("depo", data)
    return {"ok": True}


def w_star(req: dict[str, Any]) -> dict[str, Any]:
    path = dpath("ses", "yildizlar.json")
    stars = read_json(path, {})
    k = stars.setdefault(str(req["id"])[:12], {})
    if "y" in req:
        k["y"] = max(1, min(5, int(req["y"])))
    if "not" in req:
        k["not"] = str(req["not"])[:500]
    k["tarih"] = now()
    write_json(path, stars)
    return {"ok": True}


def w_update(req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/guncelleme: the person's one click; backup, swap and rollback run detached (docs/updates.md)."""
    from yerel import update

    root, url = update.package_root(), update.manifest_url()
    if root is None or not url:
        raise Refused(t("guncelleme_yok"))
    try:
        update.start(root, str(CFG["data"]), url, human_key=SECRET)  # returns at once; the copy runs beside it
    except update.Busy:  # a second click while one runs: nothing moves (the updater folder is in use)
        raise Refused(t("guncelleme_suruyor")) from None
    return {"ok": True, "basladi": True}


TOOLS_PENDING, TOOLS_APPROVED = "arac-bekleyen.json", arac_onay.APPROVED  # packages/connect quarantine (Tur 9)


def tools_home() -> Any:
    keys = connection_keys()
    return keys.parent if keys is not None else None


tool_seal, sealed_prints = arac_onay.seal, arac_onay.sealed_prints  # the seal lives in pano_core/arac_onay.py


def _tool_record(home: Any, pending: list[Any], wanted: set[str], dropped: set[str]) -> int:
    now_ok = sorted((set(sealed_prints(home)) | wanted) - dropped)
    tmp = home / (TOOLS_APPROVED + ".tmp")  # the platform folder, not the data folder (write_json's fence)
    tmp.write_text(
        json.dumps({"onayli": now_ok, "imza": tool_seal(now_ok), "tarih": now()}, ensure_ascii=False), "utf-8"
    )
    os.replace(tmp, home / TOOLS_APPROVED)
    left = [a for a in pending if isinstance(a, dict) and str(a.get("iz")) not in wanted | dropped]
    tmp = home / (TOOLS_PENDING + ".tmp")
    tmp.write_text(
        json.dumps({**read_json(str(home / TOOLS_PENDING), {}), "araclar": left}, ensure_ascii=False), "utf-8"
    )
    os.replace(tmp, home / TOOLS_PENDING)
    return len(wanted | dropped)


def w_lesson(req: dict[str, Any]) -> dict[str, Any]:
    data, p = find("projeler", req["proje"])
    name, take = ders_devri.al(dpath, p, req, now())
    save("projeler", data)
    log_change("projeler", p, "ders al\u0131nd\u0131" if take else "ders ge\u00e7ildi", "", "", name)
    return {"ok": True}


def w_tool_approve(req: dict[str, Any]) -> dict[str, Any]:
    """The person's "Approve" (iz) or "Reject" (ret) for new or changed agent tools: only prints the launcher put on
    the waiting list. A rejected tool leaves the list and stays held (the launcher lists it again if it comes back)."""
    home = tools_home()
    if home is None:
        raise ValueError(t("empty"))
    pending = read_json(str(home / TOOLS_PENDING), {}).get("araclar") or []
    waiting = {str(a.get("iz")) for a in pending if isinstance(a, dict)}
    wanted = {str(x) for x in req.get("iz") or []} & waiting
    dropped = ({str(x) for x in req.get("ret") or []} & waiting) - wanted
    _tool_record(home, pending, wanted, dropped)
    return {"ok": True, "onaylanan": len(wanted), "reddedilen": len(dropped)}


ROUTINES: Any = None  # yerel.routines.Runner: the person's routines on their own install, started in main()


def new_project_home(title: str) -> str:
    """A new project's own folder on the person's own install (yerel/runtime.projects_root), made now so the person
    finds it; '' elsewhere (the project lives under the data folder as before)."""
    if not own_desk():
        return ""
    try:
        root = importlib.import_module("yerel.runtime").projects_root(CFG["data"])
        if root is None:
            return ""
        home = medya.readable_folder(str(root), title)
        os.makedirs(os.path.join(home, "teslim", "gelen"), exist_ok=True)
    except (ImportError, OSError):
        return ""  # a folder that cannot be made: the old place, never a failed project
    return home


def project_dir(pid: str) -> str:
    """The project's folder: the one stored on its row (new projects), else <data>/projeler/<folder_key>."""
    row = next((p for p in load("projeler", []) if isinstance(p, dict) and p.get("id") == pid), None)
    stored = str((row or {}).get("klasor") or "")
    return stored if stored and os.path.isabs(stored) else dpath("projeler", folder_key(pid))


def own_desk() -> bool:
    return CFG["kind"] in ("yerel", "local") and not CFG["live"]


def w_sound_library(req: dict[str, Any]) -> dict[str, Any]:
    """Knowledge > Sounds: link the person's own sound library folder (kept as a link, nothing copied) or unlink it."""
    if sound_library is None or not own_desk():
        raise Refused(off_msg(t("w_klasor")))
    if req.get("action") == "unlink":
        save(sound_library.NAME, {})
        return {"ok": True}
    try:
        rec = sound_library.link(str(req.get("path") or ""), dpath("ses", "yildizlar.json"), now())
    except ValueError:
        return {"ok": False, "hata": t("sound_library_none")}
    save(sound_library.NAME, rec)
    return {"ok": True, "linked": rec}


def w_routine(req: dict[str, Any]) -> dict[str, Any]:
    """Radar > Routines on the person's own install: on/off, time, scope, new, run now (yerel/routines.py)."""
    from yerel import routines  # noqa: PLC0415 - own install only

    if req.get("islem") == "getir":  # bring the computer's routines: the page shows the summary and what was left out
        rows, report = routines.bring(load_w(routines.NAME), routines.scan_machine(lang()), lang(), now())
        save(routines.NAME, rows)
        return {"ok": True, **report}
    rows, run = routines.change(load_w(routines.NAME), derived().get("rutinler") or [], req, lang(), now())
    save(routines.NAME, rows)
    return {"ok": True, **({"not": routine_run(run)} if run else {})}


def routine_run(r: dict[str, Any]) -> str:
    """One routine's work: the radar presses the Radar page's own "Run radar now"; any other routine becomes a job
    in the person's agent inbox. Called under the desk LOCK (a write) or by the scheduler (takes it itself)."""
    from yerel import routines  # noqa: PLC0415 - own install only

    if r.get("is") == "radar":
        if radar_mount is None:
            return t("off_yerel", what=t("w_radar"))
        _, res = radar_mount.handle("/api/radar-tara", {}, CFG, None, True)
        if not res.get("ok"):
            return str(res.get("hata") or t("w_radar"))
        key = "radar_already" if res.get("zaten") else "radar_queued" if res.get("sirada") else "radar_started"
        return routines.m(lang(), key)
    if r.get("ajan"):  # the routine's own agent, headless in its folder; its answer lands on the card when it ends
        return routines.agent_start(
            STORE,
            r,
            lang(),
            lambda i, n, ok: routines.record(routine_update, i, n, ok, now()),
            running=lambda i: routine_update(lambda rows: routines.mark_running(rows, i)),
        )
    text = "\n".join(x for x in (f"Rutin: {r.get('ad')}", str(r.get("ne") or ""), str(r.get("kapsam") or "")) if x)
    data = load("mesajlar", [])
    msg = {"id": new_id("m"), "tarih": now(), "yazan": "Ellipix", "metin": text, "ekler": [], "etiket": "rutin"}
    data.append({**msg, "okundu": False, "yanitlar": []})  # the same shape as w_message; the agent reads it
    STORE.yaz("mesajlar", data, None)
    return routines.m(lang(), "to_agent")


def routine_update(fn: Any) -> None:
    from yerel import routines  # noqa: PLC0415 - own install only

    with LOCK:
        rows = load(routines.NAME, [])
        fn(rows)
        STORE.yaz(routines.NAME, rows, None)


def start_routines() -> None:
    global ROUTINES
    from yerel import routines  # noqa: PLC0415 - own install only

    def run(r: dict[str, Any]) -> str:
        with LOCK:
            return routine_run(r)

    ROUTINES = routines.Runner(lambda: load(routines.NAME, []), routine_update, run, lang).start()
    atexit.register(ROUTINES.stop)


WRITES = {
    "/api/v2/arac-onay": w_tool_approve,
    ROUTINE_ROUTE: w_routine,  # own install only (the refusal below lets it through there)
    **({sound_library.ROUTE: w_sound_library} if sound_library is not None else {}),  # own install only
    ders_devri.ROUTE: w_lesson,
    "/api/v2/guncelleme": w_update,
    "/api/kaydet": w_save,
    "/api/not": w_note,
    "/api/mesaj": w_message,
    "/api/yakala": w_capture,
    "/api/v2/ayar": w_settings,
    "/api/v2/fikir": lambda r: w_box("fikirler", r),
    "/api/v2/katki": lambda r: w_box("katkilar", r),
    "/api/v2/onay": w_card_decision,
    "/api/ekle": w_add,
    "/api/temizlik": w_cleanup,
    "/api/oneri": w_proposal,
    "/api/bagla": w_link,
    "/api/adim": w_step,
    "/api/proje-durum": w_project_state,
    "/api/acil": w_urgent,
    "/api/icerik": w_content,
    "/api/kartnot": w_card_note,
    duzen.SOURCE_ROUTE: w_source_edit,
    duzen.STEP_ROUTE: w_step_edit,
    "/api/ses-yildiz": w_star,
    "/api/acildi": lambda r: {"ok": True},
    "/api/v2/geri-al": w_undo,
    "/api/v2/geri-yukle": w_restore,
}
NO_VERSION_NEEDED = ("/api/acildi",)


def author() -> str:
    """Who wrote it (G-05): "sen" only for the person; an agent's text carries the agent's own name."""
    actor = getattr(REQ, "actor", None) or {}
    return "sen" if kimlik.is_human(actor) else "ajan:" + str(actor.get("id") or "ajan")[:40]


def sound_base() -> str:
    """Where the sounds are: the library the person linked (own install), else the desk's own ses/ folder."""
    if sound_library is not None and own_desk():
        linked = str((load(sound_library.NAME, {}) or {}).get("path") or "")
        if linked and os.path.isdir(linked):
            return linked
    return dpath("ses")


def sound_catalog() -> list[dict[str, Any]]:
    return [x for x in read_json(os.path.join(sound_base(), "katalog.json"), []) if isinstance(x, dict)]


def capabilities() -> dict[str, Any]:
    has_media = os.path.isdir(dpath("projeler"))
    has_sounds = bool(sound_catalog())
    return yetenek.capabilities(CFG["kind"], CFG["live"], has_media, has_sounds)


def doctor() -> dict[str, Any]:
    kind = t("kind_live" if CFG["live"] else "kind_sample" if CFG["kind"] == "sample" else "kind_owner")
    rows = [
        {"kod": "python", "ad": t("doc_py"), "durum": "tamam", "mesaj": sys.version.split()[0]},
        {"kod": "veri", "ad": t("doc_data"), "durum": "tamam" if os.path.isdir(dpath("veri")) else "hata", "mesaj": ""},
        {"kod": "kopya", "ad": t("doc_mark"), "durum": "tamam", "mesaj": t("doc_mark_ok", kind=kind)},
        {"kod": "dis", "ad": t("doc_side"), "durum": "bilgi", "mesaj": t("doc_side_ok")},
        *sync_rows(),
    ]
    broken = work_engine.bozuk_koleksiyonlar(STORE) if STORE is not None else []
    if broken:  # F3: the desk opens; the broken list is closed to cloud agents until the person repairs it
        rows.append({"kod": "bozuk", "ad": t("doc_broken"), "durum": "hata", "mesaj": ", ".join(broken)})
    return {"sonuc": rows, "hata": sum(r["durum"] == "hata" for r in rows),
            "uyari": sum(r["durum"] == "uyari" for r in rows), "zaman": now()}  # fmt: skip


def sync_rows() -> list[dict[str, Any]]:
    """#338 in the doctor: synced folder, a second computer, the sync app's conflict copies."""
    if GUARD is None:
        return []
    from pathlib import Path  # noqa: PLC0415

    from yerel import esitleme  # noqa: PLC0415

    app = esitleme.provider(CFG["data"])
    other, copies = GUARD.other, esitleme.conflicts(Path(dpath("veri")))
    return [
        {"kod": "esitleme", "ad": t("doc_sync"), "durum": "bilgi",
         "mesaj": t("doc_sync_app", app=t("app_" + app)) if app else t("doc_sync_none")},
        {"kod": "iki_bilgisayar", "ad": t("doc_two"), "durum": "uyari" if other else "tamam",
         "mesaj": t("doc_two_on", ad=other["ad"]) if other else t("doc_two_off_now")},
        {"kod": "cakisma_kopyasi", "ad": t("doc_copies"), "durum": "uyari" if copies else "tamam",
         "mesaj": t("doc_copies_n", n=len(copies)) if copies else t("doc_copies_none")},
    ]  # fmt: skip


# ---------------------------------------------------------------- HTTP
# Every response. Script/style keep 'unsafe-inline' (inline <script>, on*= handlers) and 'unsafe-eval' (Excalidraw);
# the rest pins where code, frames and forms may come from and who may frame us.
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Resource-Policy": "same-origin",
    # hata avi #26: three.js, Excalidraw and fonts are bundled; nothing loads from outside ("nothing leaves")
    "Content-Security-Policy": "; ".join(
        (
            "default-src 'self'",
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:",
            "style-src 'self' 'unsafe-inline'",
            "font-src 'self' data:",
            "img-src 'self' data: blob: https:",
            "media-src 'self' data: blob:",
            "connect-src 'self'",
            "worker-src 'self' blob:",
            "frame-src 'self' https:",
            "frame-ancestors 'self'",
            "base-uri 'self'",
            "form-action 'self'",
            "object-src 'none'",
        )
    ),
}


class Handler(BaseHTTPRequestHandler):
    server_version = "Ellipix"
    protocol_version = "HTTP/1.1"  # keep-alive with exact Content-Length; the reverse proxy stalled on HTTP/1.0 closes
    sys_version = ""
    timeout = 15  # F5: a client that sends its body slowly (or never) frees its thread after 15 s (stdlib settimeout)

    def log_message(self, *a: Any) -> None:
        pass

    def parse_request(self) -> bool:
        """Runs before every do_* (GET, POST, HEAD...): a Host we do not answer to (DNS rebinding) gets no data."""
        if not super().parse_request():
            return False
        lengths = self.headers.get_all("Content-Length") or []
        if len(lengths) > 1 or any(not v.strip().isdigit() for v in lengths):  # body boundary unclear on a kept line
            self.close_connection = True
            self.send(400, "content-length", "text/plain; charset=utf-8")
            return False
        self.path = route_aliases.internal(self.path)  # Tur 24: an English route reaches the handler of its old name
        port = self.connection.getsockname()[1]  # the port really bound (beta: Caddy sends Host 127.0.0.1:7799)
        hosts = {f"{h}:{port}" for h in ("127.0.0.1", "localhost", "[::1]")}
        hosts |= {urlparse(o).netloc.lower() for o in CFG["origins"]}  # --origin / ROTA_ORIGINS public hosts
        if (self.headers.get("Host") or "").strip().lower() in hosts:
            if STALL_S:
                INFLIGHT[threading.get_ident()] = (time.monotonic(), f"{self.command} {self.path.split('?', 1)[0]}")
            return True
        self.close_connection = True
        self.send(421, "host", "text/plain; charset=utf-8")
        self.close_after_answer()
        return False

    def handle_one_request(self) -> None:
        try:
            super().handle_one_request()
        finally:
            started = INFLIGHT.pop(threading.get_ident(), None)
            if started and time.monotonic() - started[0] > 2:
                print(
                    f"desk slow request: {started[1]} {time.monotonic() - started[0]:.1f} s",
                    file=sys.stderr,
                    flush=True,
                )

    def close_after_answer(self) -> None:
        """A refused request's body is still unread: closing on it makes Windows reset the line (RST) before the
        client has read the answer (WinError 10053/10054). Read what was sent (bounded), then end our side cleanly."""
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        try:
            self.wfile.flush()
            if 0 < n <= 1 << 20:
                self.rfile.read(n)
            self.connection.shutdown(socket.SHUT_WR)
        except OSError:
            pass  # the client has gone already

    def end_headers(self) -> None:
        lifted = getattr(self, "_lifted", ())  # the preview frame's files only (delivery.CERCEVE_BASLIK)
        for k, v in SECURITY_HEADERS.items():  # one place: send, redirect, data, stream and stdlib errors
            if k not in lifted:
                self.send_header(k, v)
        self._lifted = ()
        super().end_headers()

    def send(
        self,
        code: int,
        body: Any,
        kind: str = "application/json; charset=utf-8",
        cache: str = "no-store",
        extra: dict[str, str] | None = None,
    ) -> None:
        if isinstance(body, dict) and getattr(REQ, "written", None) and "_degisiklik" not in body:
            # undo edge (a): a write that saved and then failed still gets its one-step undo; nothing is left unundoable
            body = {**body, "_degisiklik": undo_record(REQ.written, self.path.split("?", 1)[0])}
        if getattr(REQ, "written", None):
            REQ.written = []  # recorded once; a later answer on this kept-alive thread starts clean
        if not isinstance(body, (bytes, str)):
            body = self.agent_view(body)
            body = json.dumps(body, ensure_ascii=False)
        if isinstance(body, str) and kind.startswith("application/json") and not kimlik.is_human(self.actor()):
            body = guvenlik.gizle(STORE, body)  # #406 B-5: no desk key in an answer to an agent
        b = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", cache)
        self.send_header("Content-Length", str(len(b)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.write_all(b)

    def agent_view(self, body: Any) -> Any:
        """Red line 1: every JSON answer to an agent goes through the one sensitivity filter (kart.ajana_suz)."""
        return work_engine.ajana_suz(STORE, self.actor(), body)  # never open: no filter module, no answer

    def agent_gate(self, method: str, path: str) -> bool:
        """ADR 0003: deny by default. A caller without the person's cookie reaches only AGENT_ROUTES; anything else
        answers 403 here, before any route code runs (pages, canvas, static, vendor, Radar, project reads)."""
        actor = self.actor()
        if kimlik.is_human(actor) or (method, path) in AGENT_ROUTES:
            return False
        if method == "GET" and AGENT_STATIC.fullmatch(path):
            return False
        if method == "POST" and radar_mount is not None and radar_mount.token_path(path):
            return False  # the browser extension's routes: its own key, checked inside apps/radar
        if kimlik.is_stranger(actor) and path.startswith("/api/"):
            return False  # stranger() answers 401 YEREL_ANAHTAR (the program needs the local key first)
        if (
            method == "GET"
            and path in ajan_kapisi.SAYFALAR
            and not (AGENT_KEY or PENCERE)
            and kimlik.is_browser_page_load(dict(self.headers))
        ):
            # the same trust /v2 gives a page load on a desk with no window key: take the cookie, then the page
            self.redirect(self.path, {"Set-Cookie": kimlik.cookie_header(SECRET)})
            return True
        self.close_connection = True
        if method == "POST":
            drain(self.rfile, min(int(self.headers.get("Content-Length", 0) or 0), MAX_BODY))  # Windows: no RST
        if path.startswith("/api/") and self.connection_refused(path, method, {}):
            return True  # a connection the person took back keeps its own answer (G-01: 401, or 503 unreadable)
        # a write outside the list is the person's own act (a decision, a setting): the same code the cloud gives
        code = "AGENT_CANNOT_APPROVE" if method == "POST" else "SCOPE_DENIED"
        msg = "Agents use the Ellipix tools (MCP); this route is the person's."
        self.send(
            403,
            {"ok": False, "kod": "AJAN_YOLU_DEGIL", "hata": t("ajan_yolu"), "error": {"code": code, "message": msg}},
        )
        return True

    def desk_only(self, method: str, path: str) -> bool:
        """A hosted sample copy answers a route of the person's own computer with the desk's "off in this copy"."""
        if not (hosted() and masada.listed(path, masada.DESK_ONLY)):
            return False
        if method == "POST":
            drain(self.rfile, min(int(self.headers.get("Content-Length", 0) or 0), MAX_BODY))  # Windows: no RST
        self.send(200, {"ok": False, "kapali": True, "hata": off_msg(t("w_masada"))})
        return True

    def write_all(self, b: bytes) -> None:
        # shortcut: 32 KB pieces; one big sendall was cut at 128 KB behind the beta's reverse proxy (sandboxed host)
        for i in range(0, len(b), 32768):
            self.wfile.write(b[i : i + 32768])

    def text_file(self, path: str) -> None:
        if os.path.isfile(path) and readable(path):
            return self.send(200, open(path, encoding="utf-8", errors="replace").read(), "text/plain; charset=utf-8")
        return self.send(404, "yok", "text/plain; charset=utf-8")

    def redirect(self, where: str, extra: dict[str, str] | None = None) -> None:
        self.send_response(302)
        self.send_header("Location", where)
        self.send_header("Content-Length", "0")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802 - stdlib name
        u = urlparse(self.path)
        q = parse_qs(u.query)

        def arg(k: str, v: str = "") -> str:
            return q.get(k, [v])[0]

        path = u.path
        if path == delivery.SAYFA:  # the delivery page is static (its data comes from the routes below, person only)
            return self.send(200, delivery.sayfa(), "text/html; charset=utf-8")
        if path.startswith(delivery.CERCEVE):  # the preview frame has no origin, so no cookie: the address is signed
            r = delivery.cerceve(delivery_rules.Depo(dpath("teslim")), path, SECRET.encode())
            if r is not None and len(r) == 4:
                self._lifted = tuple(r[3])
                return self.stream(r[1][1], r[2], r[3])
            return self.send(*(r or (404, {"ok": False})))
        if self.agent_gate("GET", path) or self.desk_only("GET", path):
            return
        if path in ("/", "/index.html"):
            return self.redirect("/v2")
        if path == "/api/v2/kimlik":  # the local runtime asks "is this the desk for my data folder?" (a hash, no path)
            veri = hashlib.sha256(os.path.realpath(CFG["data"]).lower().encode("utf-8")).hexdigest()[:16]
            return self.send(200, {"veri": veri})
        if path in ("/v2", "/v2/") and arg("giris"):
            # the desktop app opens the desk from its own page (another site), so the browser's page-load signal is
            # missing: a one-time ticket the app's helper wrote into the data folder stands in for it (desktop_ticket)
            if not desktop_ticket(arg("giris")):
                return self.redirect("/v2")
            # not a 302: the window's page (tauri.localhost) is another site, and a redirect it started does not carry
            # the SameSite=Strict cookie it just set, so the desk saw nobody and looped (0.3.1 fresh install, 27 Oct).
            # The next step starts from this page, the desk's own site, so the cookie goes with it.
            cookie = {"Set-Cookie": kimlik.cookie_header(SECRET)}
            return self.send(200, TICKET_PAGE, "text/html; charset=utf-8", extra=cookie)
        if path in ("/v2", "/v2/"):
            html = open(os.path.join(WEB, "index.html"), encoding="utf-8").read()
            for src in PAGE_SCRIPTS:
                tag = f'<script src="{src}"></script>\n<script src="/v2/kopya.js'
                html = html.replace('<script src="/v2/kopya.js', tag, 1)

            v = web_stamp()
            html = re.sub(r'((?:src|href)=)"(/v2/(?:bolumler/)?[a-z0-9-]+\.(?:js|css))"', rf'\1"\2?v={v}"', html)
            # the local install and the sample desk it opens (both hold the window key): the cookie came with the
            # window's ticket, or this is not the person; page-load headers can be typed by any program (G-03)
            if AGENT_KEY or PENCERE:
                if kimlik.is_human(self.actor()):
                    return self.send(200, html, "text/html; charset=utf-8")
                return self.send(200, window_only_page(), "text/html; charset=utf-8")
            human = (
                {"Set-Cookie": kimlik.cookie_header(SECRET)} if kimlik.is_browser_page_load(dict(self.headers)) else {}
            )
            return self.send(200, html, "text/html; charset=utf-8", extra=human)
        if path == "/v2/tuval.html":
            return self.canvas(arg("proje"))
        if re.fullmatch(r"/v2/(bolumler/)?[a-z0-9-]+\.(js|css)", path):
            f = os.path.join(WEB, *path[4:].split("/"))
            if os.path.isfile(f):
                kind = "text/css; charset=utf-8" if f.endswith(".css") else "text/javascript; charset=utf-8"
                # ?v=<web_stamp> stamped by /v2: new content gets a new URL, so the browser may keep this one
                return self.send(200, open(f, "rb").read(), kind, LONG_CACHE if arg("v") else "no-store")
            if path.startswith("/v2/bolumler/") and path.endswith(".js"):  # optional section not on this build
                return self.send(200, "", "text/javascript; charset=utf-8")
            return self.send(404, "yok", "text/plain; charset=utf-8")
        page = {
            "/ses": "ses.html",
            "/ses.html": "ses.html",
            "/toplanti": "toplanti.html",
            "/toplanti.html": "toplanti.html",
        }
        if path in page and os.path.isfile(os.path.join(WEB, page[path])):
            return self.send(200, open(os.path.join(WEB, page[path]), "rb").read(), "text/html; charset=utf-8")
        if path in ("/manifest.webmanifest", "/sw.js", "/icon.svg") and os.path.isfile(os.path.join(WEB, path[1:])):
            kind = {"/manifest.webmanifest": "application/manifest+json", "/icon.svg": "image/svg+xml"}.get(
                path, "text/javascript; charset=utf-8"
            )
            return self.send(200, open(os.path.join(WEB, path[1:]), "rb").read(), kind)
        if self.stranger(path) or self.connection_refused(path, "GET", {k: v[0] for k, v in q.items()}):
            return
        if STORE is not None and (stop := guvenlik.giris(STORE, self.actor(), "GET", path, {})) is not None:
            return self.send(*stop)  # #406: stop switch and the outside-text flag, before any route
        if path == "/api/v2/arac-bekleyen":  # what the launcher holds back until the person approves it
            if not kimlik.is_human(self.actor()):  # the held description is the text kept from the agent (#3)
                return self.send(403, {"ok": False, "kod": "SCOPE_DENIED", "hata": t("yabanci")})
            home = tools_home()
            return self.send(200, {"ok": True, "data": read_json(str(home / TOOLS_PENDING), {}) if home else {}})
        if path in method.ROUTES:  # #415: the server's licence and one step
            return self.send(*method.handle(path, q))
        if path == arac_onay.ROUTE:  # the sealed approved prints the launcher asks for (#3; no secret, no text)
            return self.send(*arac_onay.handle(tools_home()))
        if path == ders_devri.ROUTE:  # #142/#383: lessons of similar closed jobs, offered at this job's start
            p = next((x for x in load("projeler", []) if x.get("id") == arg("proje")), None)
            return self.send(200, {"dersler": ders_devri.oner(dpath, p) if p else []})
        if path == RADAR_FINDINGS_ROUTE:
            return self.send(200, {"ok": True, "data": self.radar_findings()})
        if radar_mount is not None and path == radar_mount.XMASA_OKU:  # #457: the X desk for the MCP read tools
            with LOCK:
                return self.send(*radar_mount.xmasa_read(CFG, arg("bolum")))
        if self.account("GET", path, q, b""):
            return
        if self.mounted("GET", path, {k: v[0] for k, v in q.items()}):
            return
        if person_card is not None and path == person_card.ROUTE:
            return self.send(*person_card.handle("GET", path, {}, person_card.memory_dir(CFG["data"]), False, ""))
        if path.startswith(delivery.ONEK):
            return self.delivery("GET", path, {k: v[0] for k, v in q.items()})
        if drive_routes is not None and path == "/api/v2/drive/durum":  # Tur 4: own install only
            if CFG["kind"] not in ("yerel", "local") or CFG["live"]:
                return self.send(200, {"ok": True, "data": {"durum": "kapali"}})
            return self.send(200, drive_routes.durum(STORE, self.actor(), {}))
        if sound_library is not None and path in (
            sound_library.ROUTE,
            sound_library.SOURCES_FOUND,
        ):  # the empty pages name what is on this computer; nothing is linked or copied here
            if not own_desk() or not kimlik.is_human(self.actor()):
                return self.send(404, {})
            work = str(importlib.import_module("yerel.runtime").read_config().get("work_folder") or "")
            if path == sound_library.SOURCES_FOUND:
                return self.send(200, {"ok": True, "data": {"found": sound_library.sources_found(work)}})
            linked = load(sound_library.NAME, {}) or None
            found = None if linked else sound_library.sounds_found(work)
            return self.send(
                200, {"ok": True, "data": {"linked": linked, "found": found, "count": len(sound_catalog())}}
            )
        if mcp_servers is not None and path == route_aliases.internal(mcp_servers.ROUTE):  # own install, the person
            if not own_desk() or not kimlik.is_human(self.actor()):
                return self.send(404, {})
            rows = mcp_servers.with_catalog(mcp_servers.listing(*mcp_servers.homes()), sources.katalog(mount_read))
            return self.send(200, {"ok": True, "data": rows})
        if takvim_google is not None and path == takvim_google.DURUM:  # #99: own install only
            if CFG["kind"] not in ("yerel", "local") or CFG["live"]:
                return self.send(200, {"ok": True, "data": {"durum": "kapali"}})
            return self.send(200, takvim_google.durum(STORE, self.actor(), {}))
        if work_engine is not None:
            if path.startswith(USAGE_PATHS):
                with LOCK:
                    usage_drops(path)
            r = work_engine.cevapla("GET", path, {k: v[0] for k, v in q.items()}, STORE, self.actor())
            if r is not None:
                return self.send(r[0], r[1])
        if path in ("/healthz", "/health"):
            return self.send(200, {"ok": True})
        if path == "/favicon.ico":
            return self.send(204, b"", "image/x-icon")
        if path == "/api/v2/kopya":
            return self.send(
                200,
                {
                    "kip": CFG["kind"],  # the cloud answers for its workspaces itself (cloud.py, #435)
                    "canli": CFG["live"],
                    "dil": lang(),
                    "yerel_ornek": CFG.get("yerel_ornek", False),
                    "kurucu": self.founder(),
                },
            )
        if path == "/api/v2/kim":
            return self.send(200, {"kim": "", "kaynak": ""})
        if path == "/api/v2/ayar":
            return self.send(200, {**settings(), "klasik": os.path.isfile(os.path.join(WEB, "ses.html"))})
        if path == "/api/v2/gecmis":
            name = arg("ad")
            if not re.fullmatch(r"[a-z0-9_]+", name or ""):  # the store's own name rule; a bad name is the caller's
                return self.send(400, {"ok": False, "kod": "AD", "hata": "ad"})
            rows = STORE.gecmis(name) if hasattr(STORE, "gecmis") else []
            return self.send(200, {"ad": name, "surum": STORE.oku(name)[1], "eski": rows})
        if path == "/api/v2/guncelleme":  # A5: does a newer version exist? (portable package; docs/updates.md)
            from yerel import update

            return self.send(200, {**update.check(lang()), "durum": update.status()})
        if path == "/api/v2/surum":
            return self.send(200, versions_now())
        if sync_guard is not None and path == sync_guard.ROUTE:  # #338: the state is a read; changes are POSTs
            if GUARD is None:
                return self.send(200, {"ok": True, "salt_okunur": False, "diger": None, "cakismalar": []})
            if not kimlik.is_human(self.actor()):
                return self.send(403, {"hata": t("w_klasor")})
            from pathlib import Path  # noqa: PLC0415

            veri = Path(dpath("veri"))
            return self.send(*sync_guard.handle({"islem": "durum"}, GUARD, STORE, LOCK, Path(CFG["data"]), veri))
        if path == "/api/v2/yetenek":
            return self.send(200, capabilities())
        if path == "/api/v2/kurulum":
            return self.send(200, {"kok": "", "port": CFG["port"], "surum": "Ellipix desk 0.1", "kurulum_md": False})
        if path == "/api/v2/lisans":
            return self.send(200, {"gecerli": False, "muaf": False, "neden": "kopya", "mesaj": t("lic")})
        if path == "/api/v2/doktor":
            return self.send(200, doctor())
        if path == "/api/v2/akis":
            return self.send(200, flow(load("projeler", []), cards()))
        if path == "/api/v2/onaylar":
            return self.send(200, [o for o in cards() if o.get("durum") == "bekliyor"])
        if path == "/api/v2/proje":
            try:
                return self.send(200, project_page(arg("id"), load("projeler", [])))
            except KeyError:
                return self.send(404, {"hata": "yok"})
        if path == "/api/v2/varlik":
            p = next((x for x in load("projeler", []) if x.get("id") == arg("id")), None)
            if not p:
                return self.send(404, {"hata": "yok"})
            jobs = project_jobs(p["id"], p)
            files = [{**x, "i": medya.job_of(x["p"], jobs)} for x in medya.assets_in(project_dir(p["id"]))]
            listed = [{"id": j["id"], "ad": j.get("ad", ""), "klasor": (j.get("klasorler") or [""])[0]} for j in jobs]
            return self.send(200, {"klasor": folder_key(p["id"]), "varliklar": files, "isler": listed})
        if path == "/api/v2/tuval":
            try:
                return self.send(200, canvas_data(arg("id")))
            except KeyError:
                return self.send(404, {"hata": "yok"})
        if path == medya.FILES_ROUTE:
            return self.send(200, {"projeler": project_files()})
        if path == teslim_masa.GALLERY_ROUTE:
            return self.send(200, read_json(os.path.join(HERE, "veri_tohum", "style_gallery.json"), {"items": []}))
        if path in ("/api/v2/kucuk", "/api/v2/dosya"):
            return self.media(path.endswith("kucuk"), arg("k", "projeler"), arg("p"))
        if path == "/api/ses":
            s_ = next((x for x in sound_catalog() if x.get("id") == arg("id")), None)
            if sound_library is not None:  # real path inside the library folder, an audio file (no ../, no link out)
                f = sound_library.file_of(s_, sound_base())
            else:
                f = str((s_ or {}).get("yol", ""))
                f = f if f and os.path.isfile(f) and inside(f, dpath("ses")) else ""
            if f:
                return self.stream(f, medya.MIME.get(os.path.splitext(f)[1].lower(), "application/octet-stream"))
            return self.send(404, {"hata": "yok"})
        if path == "/api/v2/yonetim/lisanslar":
            return self.send(200, {"liste": [], "anahtar_var": False})
        if path == "/api/ses-katalog":
            sounds = [{k: v for k, v in s.items() if k not in ("yol", "oz")} for s in sound_catalog()]
            return self.send(200, {"sesler": sounds, "yildiz": read_json(dpath("ses", "yildizlar.json"), {})})
        if path == "/api/veri":
            return self.data()
        if path == "/api/rapor":
            name = os.path.basename(arg("ad"))
            if not name.endswith(".md"):
                return self.send(404, "yok")
            path_ = dpath("raporlar", name)
            if radar_dil and os.path.isfile(path_) and readable(path_):  # #367: screen language, file unchanged
                dil = arg("dil") if arg("dil") in ("en", "tr") else lang()
                text = open(path_, encoding="utf-8", errors="replace").read()
                return self.send(200, radar_dil.cevir(text, dil), "text/plain; charset=utf-8")
            return self.text_file(path_)
        if path in ("/api/karar", "/api/ders"):
            name = os.path.basename(arg("ad"))
            sub = "kararlar" if path == "/api/karar" else "dersler"
            return self.text_file(dpath("bilgi", sub, name)) if name.endswith(".md") else self.send(404, "yok")
        if path == "/api/proje-md":
            return self.text_file(dpath("projeler", re.sub(r"[^a-z0-9-]", "", arg("k")) or "-", "PROJE.md"))
        if path == "/api/zanaat-md":
            area, name = os.path.basename(arg("alan")), arg("dosya")
            if name not in ("KONTROL", "HATALAR", "BASARILAR", "USTALIK", "KAYNAKLAR", "SORULAR"):
                return self.send(404, "yok")
            if not re.fullmatch(r"[a-z0-9-]+", area or "-"):
                return self.send(404, "yok")
            return self.text_file(dpath("zanaat", area, name + ".md"))
        if path == "/api/belge":
            k, docs = arg("k"), documents()
            if k not in docs:
                return self.send(404, "yok")
            src = str(docs[k][1])
            if CFG["live"] and src.endswith(".md") and os.path.isfile(src):  # the owner's own document list
                return self.send(200, open(src, encoding="utf-8", errors="replace").read(), "text/plain; charset=utf-8")
            return self.text_file(document_file(k, docs[k]))
        if path == "/api/ek":
            name = os.path.basename(arg("ad"))
            kind = {v: k for k, v in IMAGE_TYPES.items()}.get(os.path.splitext(name)[1])
            f = dpath("veri", "ekler", name)
            if not os.path.isfile(f) and kept_here() is not None:
                f = kept_here().attachment(name) or f  # #441: a "keep here" project's attachment
            if kind and os.path.isfile(f):
                return self.send(200, open(f, "rb").read(), kind)
            return self.send(404, "yok")
        return self.send(404, {})

    def founder(self) -> bool:
        if not kimlik.is_human(self.actor()):
            return False
        # the cloud bridge runs this handler in its own process and vouches for a founder account with the secret
        cloud = hmac.compare_digest(self.headers.get("X-Rota-Kurucu", ""), SECRET)
        return cloud or founder_desk()

    def data(self) -> None:
        d = all_data()
        if not self.founder():
            # the person's own feedback stays theirs: Setup > Feedback lists it and exports it
            me = author()
            mine = [
                f
                for f in d.get("fikirler") or []
                if str(f.get("tur", "")).startswith("geri-bildirim") and f.get("yazan") == me
            ]
            for k in FOUNDER_ONLY_DATA:
                d.pop(k, None)
            if mine:
                d["fikirler"] = mine
        d = self.agent_view(d)  # it is sent as text below (ETag), past send()'s own check
        stamp = d.pop("simdi")
        body = json.dumps(d, ensure_ascii=False)
        etag = '"' + hashlib.sha1(body.encode("utf-8"), usedforsecurity=False).hexdigest()[:20] + '"'
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return
        d["simdi"] = stamp
        b = json.dumps(d, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("ETag", etag)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.write_all(b)

    def media(self, thumb: bool, root: str, rel: str) -> None:
        if root not in ("projeler", "paylasim") or not os.path.isdir(dpath(root)):
            return self.send(200, PLACEHOLDER, "image/svg+xml", "max-age=3600")
        head, _, rest = rel.replace("\\", "/").partition("/")
        row = next((p for p in load("projeler", []) if root == "projeler" and isinstance(p, dict)
                    and p.get("klasor") and folder_key(str(p.get("id"))) == head), None)  # fmt: skip
        try:  # a project with its own folder (Documents/Ellipix/<name>): the path after its key is inside that folder
            full = medya.safe_path(str(row["klasor"]), rest) if row else medya.safe_path(dpath(root), rel)
        except ValueError:
            return self.send(400, {"hata": "yol"})
        # .json and .pdf are no media kinds (no gallery card), only a preview
        if not os.path.isfile(full) or not (medya.kind_of(full) or full.lower().endswith((".json", ".pdf"))):
            return self.send(200, PLACEHOLDER, "image/svg+xml", "max-age=3600")
        if thumb:
            small = medya.thumbnail(dpath("kucuk"), full)
            if small:
                return self.send(200, open(small, "rb").read(), "image/jpeg", "max-age=86400")
            if medya.kind_of(full) != "kare":
                return self.send(200, PLACEHOLDER, "image/svg+xml", "max-age=3600")
        return self.stream(full, medya.MIME.get(os.path.splitext(full)[1].lower(), "application/octet-stream"))

    def delivery(self, method: str, path: str, req: dict[str, Any]) -> None:
        """d6 routes (pano_core.teslim): the person's own; packs live in <data>/teslim, one version written once."""
        if not kimlik.is_human(self.actor()):
            return self.send(403, {"ok": False, "kod": "insan_karari", "hata": t("ajan_yolu")})
        own = CFG["kind"] in ("yerel", "local") and not CFG["live"]
        r = delivery.handle(
            method,
            path,
            req,
            STORE,
            delivery_rules.Depo(dpath("teslim")),
            project_dir,
            self.actor(),
            delivery.cek_bulut if own else None,
            SECRET.encode(),
        )
        if r is None or len(r) == 2:
            return self.send(*(r or (404, {"ok": False})))
        if isinstance(r[1], tuple):
            return self.stream(r[1][1], r[2], r[3])
        return self.send(r[0], r[1], r[2], extra=r[3])

    def stream(self, path: str, kind: str, extra: dict[str, str] | None = None) -> None:
        """Send a file with Range support (seek in videos); never loaded whole into memory."""
        size = os.path.getsize(path)
        start, end, code = 0, size - 1, 200
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", "") or "")
        if m and size:
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            elif m.group(2):
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            code = 206
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        try:
            with open(path, "rb") as f:
                f.seek(start)
                left = end - start + 1
                while left > 0:
                    chunk = f.read(min(1 << 16, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (ConnectionError, OSError):
            self.close_connection = True  # the browser cancels while seeking; normal

    @staticmethod
    def is_mounted(path: str) -> bool:
        return (
            (first_run is not None and path == getattr(first_run, "ROUTE", "/api/v2/ilk-deneyim"))
            or (flags is not None and path == flags.ROUTE)
            or path in sources.ROUTES
            or (my_rules is not None and path in my_rules_paths())
            or (my_rules is not None and path == radar_proje.ROUTE)
            or (radar_mount is not None and path == xmasa_proje.ROUTE)
            or (
                canvas_routes is not None
                and (path in getattr(canvas_routes, "POSTS", {}) or path in getattr(canvas_routes, "GETS", {}))
            )
        )

    def mounted(self, method: str, path: str, req: dict[str, Any]) -> bool:
        """WS-3/WS-4 routes. They read and write through the store (versions, history, live view read-only)."""
        r: Any = None
        if first_run is not None:
            r = first_run.handle(method, path, req, mount_read, mount_write)
        if r is None and flags is not None and path == flags.ROUTE:
            # only a person turns abilities on; an agent never widens its own reach
            if method == "POST" and not kimlik.is_human(self.actor()):
                r = (403, {"ok": False, "hata": "insan"})
            else:
                # one key merged into the settings read fresh under the lock: a stale page version is no lost update
                if isinstance(getattr(REQ, "client", None), dict):
                    REQ.client.pop("ayarlar_v2", None)
                r = flags.handle(method, path, req, mount_read, mount_write)
        if r is None and path in sources.ROUTES:
            r = sources.handle(method, path, req, mount_read, mount_write, self.actor())
        if r is None and my_rules is not None:
            r = my_rules.handle(method, path, req, mount_read, mount_write, self.actor())
        if r is None and my_rules is not None and method == "POST":
            r = radar_proje.handle(path, req, mount_read, mount_write, self.actor(), finding)
        if r is None and radar_mount is not None and method == "POST":
            r = xmasa_proje.handle(
                path, req, mount_read, mount_write, self.actor(), lambda q: radar_mount.xmasa_shared(CFG, q)
            )
        if r is None and canvas_routes is not None:
            raw = self.path if method == "GET" else urlparse(self.path).path
            r = canvas_routes.cevapla(MountIO(), method, raw, req if method == "POST" else None, self.headers)
        if r is None:
            return False
        if first_run is not None and radar_mount and method == "POST" and path == first_run.ROUTE and r[0] == 200:
            picked = {str(x) for x in req.get("kaynaklar") or []}
            try:  # the first run's Radar sources make a scan possible right away (VAAT-KANIT #1)
                radar_mount.prepare(
                    CFG,
                    [s for s in first_run.starter_pack()["sources"] if s.get("id") in picked],
                    [str(g) for g in req.get("hedefler") or []],
                    str(req.get("dil") or lang()),
                    str(req.get("hayal") or ""),  # no fitting seed: the first scan reads the person's own words
                )
            except OSError as e:
                print(f"radar prepare failed: {e}", file=sys.stderr, flush=True)
        extra = {}
        written = getattr(REQ, "written", None) if method == "POST" else None
        body = r[1]
        if written and isinstance(body, dict):
            body = {**body, "_degisiklik": undo_record(written, path), "_surum": {w["ad"]: w["surum"] for w in written}}
        kind = r[2] if len(r) > 2 and r[2] else "application/json; charset=utf-8"
        # shortcut: vendor/excalidraw is pinned to 0.17.6 at a fixed URL; an upgrade must move it to a new folder name
        cache = LONG_CACHE if r[0] == 200 and path.startswith("/v2/vendor/") else "no-store"
        self.send(r[0], body, kind, cache, extra=extra)
        return True

    def account(self, method: str, path: str, query: dict[str, Any], raw: Any) -> bool:
        """WS-7 mount: account and admin routes answer first when that module is present."""
        if account_routes is None or not account_routes.mine(path):
            return False
        try:
            data = json.loads(raw) if isinstance(raw, bytes) and raw else {}  # a backup upload comes as a file
        except ValueError:
            data = {}
        call = {
            "method": method,
            "path": path,
            "query": {k: v[0] for k, v in query.items()},
            "headers": dict(self.headers),
            "body": raw,
            "data": CFG["data"],
            "json": data,
            # a request that carries a key is an agent here even with the cookie (account and admin, WS-7 rule)
            "human": kimlik.is_human(self.actor()) and not self.headers.get("Authorization"),
            "origin": self.headers.get("Origin", ""),
            "origins": set(CFG["origins"]),
            "api": CFG.get("api", ""),
        }
        if account_routes.rewrites_folder(path, self.command):
            # account deletion and a clean start rewrite the data folder: no other write meanwhile
            with LOCK:
                rep_ = account_routes.handle(call)
        else:
            rep_ = account_routes.handle(call)
        if rep_ is None:
            return False
        self.send(rep_.status, rep_.body, rep_.kind, extra=rep_.headers)
        return True

    def actor(self) -> dict[str, Any]:
        a = kimlik.resolve(dict(self.headers), SECRET, AGENT_KEY, PREVIOUS)
        if a.get("kind") == "agent":  # audit Tur 10 E2: over HTTP a name is only the agent's word...
            a["kanal"] = "http"
            keys, who = connection_keys(), str(a.get("id") or "")
            given = kimlik._bearer(dict(self.headers))  # noqa: SLF001
            try:  # ...unless it also holds that connection's own key
                own = (
                    (keys / who).read_text("utf-8").strip()
                    if keys is not None and re.fullmatch(r"[\w.-]+", who)
                    else ""
                )
            except OSError:
                own = ""
            a["kendi_anahtar"] = bool(own and given and hmac.compare_digest(own.encode(), given.encode()))
        return a

    def connection_refused(self, path: str, method: str, args: dict[str, Any]) -> bool:
        """G-01: a connection the person took back (key moved to anahtarlar/iptal, or record "kaldirildi"), turned off,
        or not given this project is refused here, on every path: through our MCP server and straight at the desk with
        the desk key. "Ask first" stays with the MCP gate (one yes = one call)."""
        actor = self.actor()
        who = str(actor.get("id") or "")
        if kimlik.is_human(actor) or not AGENT_KEY or not who.startswith("bag_") or not path.startswith("/api/"):
            return False
        keys = connection_keys()
        # the exact name: a file system's own folding must not make `bag_x.` or `bag_X` pass as `bag_x` (audit Y7)
        gone = keys is not None and not ((keys / who).is_file() and who in {p.name for p in keys.iterdir()})
        if baglantilar is None:  # never open: a desk that cannot read connections refuses every agent connection
            self.send(503, {"ok": False, "kod": "BAGLANTI_DENETIMI_YOK", "hata": t("yabanci")})
            return True
        rec = baglantilar.bul(STORE, who) if STORE is not None else None
        if gone or (rec or {}).get("durum") == "kaldirildi":
            self.close_connection = True
            self.send(401, {"ok": False, "kod": "BAGLANTI_KALDIRILDI", "hata": t("yabanci")})
            return True
        if rec is None or path in CONNECTION_FREE:
            return False
        level = {**baglantilar.VARSAYILAN_IZIN, **(rec.get("izin") or {})}["oku" if method == "GET" else "yaz"]
        shared = (rec.get("erisim") or {}).get("projeler", "hepsi")
        pid = baglantilar._kart_projesi(STORE, args) if shared != "hepsi" else ""
        pid = pid or (str(args.get("id") or "") if path in ("/api/v2/proje", "/api/v2/tuval", "/api/v2/varlik") else "")
        if level == "kapali" or (shared != "hepsi" and (pid not in shared if pid else path in CONNECTION_WIDE)):
            self.send(403, {"ok": False, "error": {"code": "SCOPE_DENIED", "message": "The person turned this off for "
                      "this connection in Ellipix > Connections."}, "kod": "SCOPE_DENIED"})  # fmt: skip
            return True
        return False

    def radar_findings(self) -> dict[str, Any]:
        """Audit #5: the strongest Radar findings; a link to a project this connection was not given is left out."""
        found = json.loads(json.dumps(all_data().get("radar_onemli") or {}))
        actor = self.actor()
        rec = None
        if not kimlik.is_human(actor) and baglantilar is not None and STORE is not None:
            rec = baglantilar.bul(STORE, str(actor.get("id") or ""))
        shared = ((rec or {}).get("erisim") or {}).get("projeler", "hepsi")
        if shared != "hepsi":
            for c in list(found.get("liste") or []) + list(found.get("diger") or []):
                pid = (c.get("proje") or {}).get("id") or str(c.get("akibet") or "").removeprefix("proje:")
                if pid and pid not in shared:
                    c.pop("proje", None)
                    if str(c.get("akibet") or "").startswith("proje:"):
                        c.pop("akibet", None)
        return found

    def stranger(self, path: str) -> bool:
        """Answered 401 here: an /api/ call from a program on this computer that is neither the person nor an agent
        holding the local key (Tur 1)."""
        if not AGENT_KEY or not path.startswith("/api/") or path in OPEN_TO_STRANGERS:
            return False
        if radar_mount is not None and radar_mount.token_path(path):  # the browser extension checks its own key
            return False
        if not kimlik.is_stranger(self.actor()):
            return False
        self.close_connection = True
        self.send(
            401, {"ok": False, "kod": "YEREL_ANAHTAR", "hata": t("yabanci")}, extra={"X-Rota-Kod": "YEREL_ANAHTAR"}
        )
        return True

    def canvas(self, pid: str) -> None:
        html = open(os.path.join(WEB, "tuval.html"), encoding="utf-8").read()
        payload: dict[str, Any] = {"kip": CFG["kind"]}
        if pid:
            try:
                payload["proje"] = canvas_data(pid)
            except KeyError:
                return self.send(404, "yok", "text/plain; charset=utf-8")
        inject = "<script>window.ROTA=" + json.dumps(payload, ensure_ascii=False).replace("</", "<\\/") + ";</script>"
        return self.send(200, html.replace("<!--ROTA-->", inject, 1), "text/html; charset=utf-8")

    def do_POST(self) -> None:  # noqa: N802 - stdlib name
        # a refused POST may leave its body unread: never reuse that connection. Once the whole body is read the
        # connection stays open (keep-alive): closing after every save left one socket in TIME_WAIT per write, and a
        # busy canvas on a loaded Windows machine ran out of them (Chrome: ERR_NO_BUFFER_SPACE, maket FT-110)
        keep = not self.close_connection and not self.headers.get("Transfer-Encoding")
        self.close_connection = True
        path = urlparse(self.path).path
        origin = self.headers.get("Origin", "")
        if self.agent_gate("POST", path) or self.desk_only("POST", path) or self.stranger(path):
            return
        radar = radar_mount is not None and radar_mount.mine(path)  # WS-9; the extension route checks its own key
        if origin and origin.rstrip("/") not in CFG["origins"] and not (radar and radar_mount.token_path(path)):
            drain(self.rfile, min(int(self.headers.get("Content-Length", 0) or 0), MAX_BODY))  # Windows: no RST
            return self.send(403, {"hata": "koken"})
        try:
            size = int(self.headers.get("Content-Length", 0) or 0)
            restore = account_routes is not None and path == account_routes.RESTORE
            if size > (account_routes.backup.MAX_BACKUP if restore else MAX_BODY):
                drain(self.rfile, size)  # read to the end: the browser then gets this answer, not a broken connection
                if restore:
                    rep_ = account_routes.too_big(CFG["data"])
                    return self.send(rep_.status, rep_.body)
                raise ValueError("cok buyuk")
            raw: Any = spool(self.rfile, size) if restore else self.rfile.read(size)
            self.close_connection = not (keep and not restore and len(raw) == size)
            try:
                if self.account("POST", path, {}, raw):
                    return
            finally:
                if restore:
                    raw.close()
            req = json.loads(raw or b"{}")
            if not isinstance(req, dict):
                raise ValueError("istek")
            REQ.actor, REQ.versions, REQ.written = self.actor(), {}, []
            REQ.dil = self.headers.get("X-Rota-Dil", "")  # the page's language (lang())
            REQ.client = client_versions(self.headers, req)
            req.pop("_surum", None)
            # F4: one key per queued write (web/urun.js); the same key again is the same write, never a second one
            key = re.sub(r"[^\w-]", "", self.headers.get("X-Rota-Anahtar") or "")[:64]
            if self.connection_refused(path, "POST", req):
                return
            if STORE is not None and (stop := guvenlik.giris(STORE, REQ.actor, "POST", path, req)) is not None:
                return self.send(*stop)  # #406: stop switch, a desk key in the body, images become links
            if radar:
                if REQ.client is None and not radar_mount.agent_post(path):  # WS-1 lock; the extension uses its key
                    return self.send(
                        428, {"hata": t("surum_gerekli"), "kod": "SURUM_GEREKLI", "_surumler": versions_now()}
                    )
                # audit #3; when Radar is off here, its own honest "off in this copy" answer comes first
                off = not radar_mount.serves(CFG)  # audit #26: not active(), which is False before the first request
                # G2: an agent reaches Radar only through its token routes (the extension's own key, checked there)
                # and the X desk's draft hand-back (x_desk_prepare, #457)
                if not off and not kimlik.is_human(REQ.actor) and not radar_mount.agent_post(path):
                    raise kurallar.RuleError("insan_karari", 403)
                with LOCK:
                    return self.send(*radar_mount.handle(path, req, CFG, self.headers, kimlik.is_human(REQ.actor)))
            # one path, one meaning: /api/v2/tuval/bagla links work cards (WS-2), /api/v2/tuval/adim-bagla links one
            # project's canvas steps (WS-3)
            if work_engine is not None:
                with LOCK:
                    usage_drops(path)
                    keyed = {"idempotency_key": key, **req} if key else req  # cevapla keeps its own record of it
                    # K-37 + I5: the work engine writes through the store, not save(); each of its writes records
                    # exactly what it changed (pano_core.geri), so a person's edit in between is never undone
                    rec: list[dict[str, Any]] = []
                    tok = undo_capture.KAYIT.set(rec)
                    try:
                        r = work_engine.cevapla("POST", path, keyed, STORE, REQ.actor)
                    finally:
                        undo_capture.KAYIT.reset(tok)
                    if r is not None and isinstance(r[1], dict) and rec:  # (a): a failed answer that wrote too
                        r = (r[0], {**r[1], "_degisiklik": undo_record(rec, path, key)}, *r[2:])
                    if r is not None and r[0] == 200 and CFG["kind"] in ("yerel", "local"):
                        from yerel import ajan_bagla  # noqa: PLC0415 - local install only

                        try:  # the agent's wake-up note and, on a first assignment, the work folder's rules
                            ajan_bagla.after_work(path, req, load("kartlar", []))
                        except (OSError, LookupError, subprocess.SubprocessError) as e:
                            print(f"assignment note failed: {e}", file=sys.stderr, flush=True)
                if r is not None:
                    return self.send(r[0], r[1])
            if path.startswith(delivery.ONEK):
                if CFG["live"]:
                    raise Refused(t("salt_okunur"))
                with LOCK:
                    return self.delivery("POST", path, req)
            if person_card is not None and path in (person_card.ROUTE, person_card.PROPOSE):
                if CFG["live"]:
                    raise Refused(t("salt_okunur"))
                with LOCK:  # files in the memory folder, not store collections: no version header needed
                    return self.send(
                        *person_card.handle(
                            "POST",
                            path,
                            req,
                            person_card.memory_dir(CFG["data"]),
                            kimlik.is_human(REQ.actor),
                            str(REQ.actor.get("id") or "agent"),
                        )
                    )
            if path == SAMPLE_ROUTE:  # "Look at the sample first": the sample on its own desk, own folder
                if CFG["kind"] not in ("yerel", "local") or CFG["live"]:
                    raise Refused(off_msg(t("w_ornek")))
                if not kimlik.is_human(REQ.actor):
                    return self.send(403, {"hata": t("w_ornek")})
                from yerel import runtime as local_runtime  # local install only; the beta never reaches here
                from yerel import veri_klasoru  # noqa: PLC0415

                # a one-time ticket signs the person in on the sample desk too (its "Back to my space" needs that)
                url = veri_klasoru.open_desk(local_runtime.sample_dir(), sample=True)
                return self.send(200, {"ok": True, "url": url})
            if sync_guard is not None and path == sync_guard.ROUTE:  # before the read-only gate: "continue here"
                if GUARD is None:
                    return self.send(200, {"ok": True, "salt_okunur": False, "diger": None, "cakismalar": []})
                if not kimlik.is_human(REQ.actor):
                    return self.send(403, {"hata": t("w_klasor")})
                from pathlib import Path  # noqa: PLC0415

                return self.send(*sync_guard.handle(req, GUARD, STORE, LOCK, Path(CFG["data"]), Path(dpath("veri"))))
            if path in (DATA_FOLDER_ROUTE, OWN_ROUTE):  # Settings > Your data folder; the sample's "Back to my space"
                own = path == OWN_ROUTE
                allowed = CFG.get("yerel_ornek") if own else CFG["kind"] in ("yerel", "local")
                if CFG["live"] or not allowed:
                    raise Refused(off_msg(t("w_klasor")))
                if not kimlik.is_human(REQ.actor):
                    return self.send(403, {"hata": t("w_klasor")})
                from pathlib import Path  # noqa: PLC0415 - local install only

                from yerel import veri_klasoru  # noqa: PLC0415 - local install only; the beta never reaches here

                return self.send(
                    *(veri_klasoru.own_workspace() if own else veri_klasoru.handle(req, Path(CFG["data"])))
                )
            if path in (
                AGENT_ROUTE,
                FOLDER_ROUTE,
            ):  # "Ajanini bagla" (shows, connects after a yes, undoes) + work folder
                if CFG["kind"] not in ("yerel", "local") or CFG["live"]:
                    # the sample desk is on the person's own computer: no "only in an install" (hata avi, kalan #4)
                    raise Refused(off_msg(t("w_ajan_bagla_ornek" if CFG.get("yerel_ornek") else "w_ajan_bagla")))
                if not kimlik.is_human(REQ.actor):  # an agent never connects itself into another agent
                    return self.send(403, {"hata": t("w_ajan_bagla")})
                from pathlib import Path  # noqa: PLC0415 - local install only, like the import below

                from yerel import ajan_bagla  # local install only; the beta never reaches here

                need = onam.eksik(STORE) if path == AGENT_ROUTE and req.get("islem") == "bagla" else []
                if need:  # #227: the person's own 'read, understood' comes before their agent is connected
                    tr = "Ba\u011flamadan \u00f6nce 'Okudum, anlad\u0131m' ad\u0131m\u0131 gerekli."
                    msg = tr if lang() == "tr" else "Before connecting, the 'read and understood' step comes first."
                    return self.send(403, {"hata": msg, "kod": "ONAM_GEREKLI", "eksik": need})
                fn = ajan_bagla.handle if path == AGENT_ROUTE else ajan_bagla.folder
                return self.send(*fn(req, Path(CFG["data"])))
            if drive_routes is not None and path.startswith("/api/v2/drive/"):  # Tur 4: Google Drive, own install
                if CFG["kind"] not in ("yerel", "local") or CFG["live"]:
                    raise Refused(off_msg("Google Drive"))
                d_fn = {
                    "/api/v2/drive/ayar": drive_routes.ayar,
                    "/api/v2/drive/bagla": drive_routes.bagla,
                    "/api/v2/drive/secici": drive_routes.secici,
                    "/api/v2/drive/ekle": lambda s_, a_, r_: drive_routes.ekle(s_, a_, r_, CFG["data"]),
                    "/api/v2/drive/kaldir": drive_routes.kaldir,
                }.get(path)
                if d_fn is None:
                    return self.send(404, {})
                if path == "/api/v2/drive/secici":  # the picker page answers only to this desk's own address
                    req["koken"] = "http://" + (self.headers.get("Host") or "")
                try:  # no desk LOCK: these wait on Google; the store locks each write itself
                    return self.send(200, d_fn(STORE, REQ.actor, req))
                except drive_routes.Hata as e:
                    return self.send(e.status, e.zarf())
            if takvim_google is not None and path in takvim_google.ROUTES:  # #99: Google Calendar, own install
                if CFG["kind"] not in ("yerel", "local") or CFG["live"]:
                    raise Refused(off_msg("Google Calendar"))
                try:  # no desk LOCK: these wait on Google; the store locks each write itself
                    return self.send(200, takvim_google.ROUTES[path](STORE, REQ.actor, req))
                except takvim_google.Hata as e:
                    return self.send(e.status, e.zarf())
            fn = WRITES.get(path)
            if path in TO_AGENT and CFG["kind"] in ("yerel", "local") and not CFG["live"]:
                fn = TO_AGENT[path]
            elif (path in DISABLED or path.startswith(("/api/v2/duzen/", "/api/v2/yonetim/"))) and not (
                (path == ROUTINE_ROUTE and own_desk()) or fn in (w_source_edit, w_step_edit)
            ):
                key = DISABLED.get(path) or ("w_duzen" if "/duzen/" in path else "w_yonetim")
                raise Refused(off_msg(t(key)))
            if fn is None and not self.is_mounted(path):
                return self.send(404, {})
            if CFG["live"] and path != "/api/acildi":
                raise Refused(t("salt_okunur"))
            if REQ.client is None and path not in NO_VERSION_NEEDED:  # every write names the versions it read
                return self.send(428, {"hata": t("surum_gerekli"), "kod": "SURUM_GEREKLI", "_surumler": versions_now()})
            if fn is None:
                with LOCK:
                    kurallar.human_only(REQ.actor, path, req, [])
                    REQ.writing = True
                    try:
                        self.mounted("POST", path, req)
                    finally:
                        REQ.writing = False
                return
            # G1: the old desk writes are the person's face; agents write through the work engine (cevapla), which
            # stamps the origin and holds a private project's work to its lease. The gate stops them first; this stays.
            if not kimlik.is_human(REQ.actor):
                raise kurallar.RuleError("insan_karari", 403)
            with LOCK, work_engine.kira_baglami(STORE, REQ.actor, req):  # F2: an unnamed write takes the held card
                if key and (seen := repeat_of(path, key)) is not None:
                    return self.send(200, seen)
                kurallar.human_only(REQ.actor, path, req, load("projeler", []))
                result = fn(req)
                if work_engine is not None and path in ("/api/kaydet", "/api/v2/onay"):
                    from pano_core import uyandirici  # noqa: PLC0415 - wakes an agent waiting on this answer

                    try:  # best effort: a failed wake-up never turns the person's saved answer into an error
                        uyandirici.sonra("POST", path, req, 200, STORE)
                    except Exception as e:  # noqa: BLE001
                        print(f"wake-up note failed: {e}", file=sys.stderr, flush=True)
                if takvim_google is not None and path == "/api/v2/onay" and CFG["kind"] in ("yerel", "local"):
                    threading.Thread(target=calendar_after, args=(str(req.get("id") or ""),), daemon=True).start()
                if REQ.written and isinstance(result, dict):
                    result["_degisiklik"] = undo_record(REQ.written, path)
                    result["_surum"] = {w["ad"]: w["surum"] for w in REQ.written}
                if key:
                    remember_repeat(path, key, result)
            return self.send(200, result)
        except kurallar.RuleError as e:
            return self.send(e.status, {"hata": t(e.code, detail=e.detail), "kod": e.code})
        except work_engine.Hata as e:
            return self.send(e.status, {**e.zarf(), "hata": e.message, "kod": (e.data or {}).get("kod", e.code)})
        except undo_capture.ZatenGeriAlindi:
            return self.send(409, {"hata": t("geri_zaten"), "kod": "ZATEN_GERI_ALINDI"})
        except undo_capture.Degisti as e:
            return self.send(409, {"hata": t("geri_degisti", oge=e.oge), "kod": "DEGISTI", "kayit": e.ad})
        except VersionConflict as e:
            return self.send(
                409,
                {
                    "hata": t("cakisma"),
                    "kod": "VERSION_CONFLICT",
                    "kayit": str(e).split(":")[0],
                    "_surumler": versions_now(),
                },
            )
        except ReadOnly:
            iki = GUARD is not None and GUARD.read_only  # #338: open on another computer, not the owner live view
            return self.send(200, {"ok": False, "kapali": True, "hata": t("salt_okunur_iki" if iki else "salt_okunur")})
        except Refused as e:
            return self.send(200, {"ok": False, "kapali": True, "hata": str(e)})
        except KeyError:
            return self.send(400, {"hata": t("no_item")})
        except StopIteration:
            return self.send(400, {"hata": t("no_item")})
        except (ValueError, TypeError, PermissionError) as e:
            return self.send(400, {"hata": str(e) or type(e).__name__})


MAX_BODY = 40 * 1024 * 1024  # any other request; a backup upload has its own limit (hesap/backup.py MAX_BACKUP)


def drain(src: Any, size: int) -> None:
    while size > 0:
        got = src.read(min(size, 1 << 20))
        if not got:
            return
        size -= len(got)


def spool(src: Any, size: int) -> Any:
    """A backup upload goes to a temporary file in 1 MB pieces, never whole in memory."""
    f = tempfile.SpooledTemporaryFile(max_size=8 << 20)
    while size > 0:
        got = src.read(min(size, 1 << 20))
        if not got:
            break
        f.write(got)
        size -= len(got)
    f.seek(0)
    return f


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64
    # Windows: SO_REUSEADDR lets a second server bind a port another desk is already serving, and requests then
    # reach either one (CI saw the old 0.1.0 desk answer for a freshly rolled-back one). One desk per port, always.
    allow_reuse_address = sys.platform != "win32"

    def server_bind(self) -> None:
        if sys.platform == "win32":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)  # type: ignore[attr-defined]
        super().server_bind()

    def handle_error(self, request: Any, client_address: Any) -> None:
        if not isinstance(sys.exc_info()[1], ConnectionError):  # a browser dropping a keep-alive socket is normal
            super().handle_error(request, client_address)


def accept_queue(port: int, table: str) -> int:
    """Connections waiting in the accept queue of our listening socket, from a /proc/net/tcp(6) table (Linux: a LISTEN
    row, state 0A, carries that count as its rx_queue)."""
    n = 0
    for row in table.splitlines()[1:]:
        f = row.split()
        if len(f) > 4 and f[3] == "0A" and int(f[1].rsplit(":", 1)[1], 16) == port:
            n += int(f[4].split(":")[1], 16)
    return n


def stall_watch(port: int, limit: float) -> None:
    """ROTA_STALL_DUMP_S: every thread's stack to stderr when a request has run `limit` seconds, when connections wait
    unaccepted that long, or, from faulthandler's own C thread, when this loop itself cannot run (a held GIL, a frozen
    process)."""
    told: set[tuple[int, float]] = set()
    waiting = 0.0
    while True:
        faulthandler.dump_traceback_later(limit + 5)  # re-armed every second: fires only when this thread is starved
        time.sleep(1)
        now = time.monotonic()
        late = [(t, s) for t, s in list(INFLIGHT.items()) if now - s[0] > limit and (t, s[0]) not in told]
        try:
            q = sum(accept_queue(port, open(f, encoding="ascii").read()) for f in ("/proc/net/tcp", "/proc/net/tcp6"))
        except OSError:
            q = 0
        waiting = (waiting or now) if q else 0.0
        if late or (waiting and now - waiting > limit):
            what = [f"{s[1]} {now - s[0]:.0f} s" for _, s in late] or [
                f"{q} connections unaccepted {now - waiting:.0f} s"
            ]
            print(f"desk stall: {'; '.join(what)}", file=sys.stderr, flush=True)
            faulthandler.dump_traceback(sys.stderr, all_threads=True)
            told |= {(t, s[0]) for t, s in late}
            waiting = now if waiting else 0.0  # one dump per stuck stretch of `limit` seconds


def daily_backups(data: str, stop: threading.Event | None = None) -> None:
    """The person's own install: one backup a day into <data>/yedekler, newest 7 kept (Settings > Backup lists them).
    Only the beta's account server did this before; on the desktop "Daily backups" stayed empty (hata avi D9)."""
    stop = stop or threading.Event()
    while True:
        try:
            # audit K4: a read-only second computer writes nothing into the shared folder, backups included
            writable = GUARD is None or not GUARD.read_only
            if account_routes and writable and os.path.isfile(os.path.join(data, "veri", "projeler.json")):
                account_routes.backup.auto_backup(data)
            here = kept_here()
            if account_routes and writable and here is not None and here.ids():  # #441: their backup stays here
                account_routes.backup.auto_backup(str(here.kok))
        except (OSError, ValueError) as e:  # BackupError is a ValueError: a backup over the limit never stops the desk
            print(f"daily backup failed: {e}", file=sys.stderr, flush=True)
        if stop.wait(3600):
            return


def desk_watchdog(stop: threading.Event | None = None) -> None:
    """Audit #23: the person's own desk checks for stuck agent work once an hour, like the cloud clock does."""
    stop = stop or threading.Event()
    while not stop.wait(3600):
        try:
            with LOCK:
                kart.bekci(STORE)
            from pano_core import olcum  # noqa: PLC0415

            olcum.bekci(STORE, LOCK)  # did-it-work measures due today, read by code (network outside the lock)
        except Exception as e:  # noqa: BLE001 - the watchdog never stops the desk
            print(f"watchdog failed: {e}", file=sys.stderr, flush=True)


def window_link(host: str, port: int) -> str:
    """G3 (Tur 11): a desk started by hand on the person's own folder holds a window key too. Page-load headers can
    be typed by any program on this computer, so the person's cookie comes only with the one-time link returned
    here (one use, two minutes: kimlik.TICKET_SECONDS). "" when the desk already has a key or serves only the sample.
    Every kind with a real folder gets a key: yerel/local, owner (the founder's copy, a new empty install) and the
    live view (Tur 11 audit H2)."""
    global PENCERE, ELLE
    if (CFG["kind"] == "sample" and not CFG["live"]) or AGENT_KEY or PENCERE:
        return ""
    PENCERE, ELLE = kimlik.new_secret(), True
    return f"http://{host}:{port}/v2?giris={kimlik.ticket(PENCERE)}"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Ellipix desk (Pano 2.0 product copy)")
    ap.add_argument("--data", default=os.environ.get("ROTA_DATA_DIR", os.path.join(HERE, "sample")))
    ap.add_argument("--port", type=int, default=int(os.environ.get("ROTA_PORT", "7798")))
    ap.add_argument("--host", default=os.environ.get("ROTA_HOST", "127.0.0.1"))
    ap.add_argument(
        "--origin", action="append", default=[o for o in os.environ.get("ROTA_ORIGINS", "").split(",") if o]
    )
    a = ap.parse_args(argv)
    configure(a.data, a.port, tuple(a.origin))
    from pano_core import plan  # noqa: PLC0415

    threading.Thread(target=plan.paket_kaynagi, daemon=True).start()  # G-06: a shipped desk renews its packs now
    if CFG["kind"] in ("yerel", "local") and not CFG["live"]:
        start_guard()
    link = window_link(a.host, a.port)
    if not AGENT_KEY and not CFG["live"]:
        remember_secret(CFG["data"])
    if CFG["kind"] in ("yerel", "local") and not CFG["live"]:  # not the sample, not a read-only copy
        from yerel import ajan_bagla  # noqa: PLC0415 - local install only

        ajan_bagla.executor_wiring(CFG["data"])  # d1: the person's own CLI agents run through the one executor gate
        agent_panel.file_lock.start_watcher(STORE)  # the lock works whether or not the panel is open
        threading.Thread(target=daily_backups, args=(CFG["data"],), daemon=True).start()
        threading.Thread(target=desk_watchdog, daemon=True).start()
        start_routines()  # Radar > Routines run while the desk is open; a run missed while closed runs once now
    srv = Server((a.host, a.port), Handler)
    if CFG["kind"] in ("yerel", "local") and not CFG["live"]:
        from pathlib import Path  # noqa: PLC0415

        from yerel import runtime  # noqa: PLC0415 - local install only

        runtime.note_running(Path(CFG["data"]), a.port)
    if STALL_S:
        threading.Thread(target=stall_watch, args=(a.port, STALL_S), daemon=True, name="stall-watch").start()
    print(f"Ellipix desk ({CFG['kind']}) on http://{a.host}:{a.port}/v2", flush=True)
    if link:  # one use, two minutes (kimlik.TICKET_SECONDS); start the desk again for a new one
        print(f"Open your desk (one-time link, 2 minutes): {link}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
