"""Where the product Radar reads and writes, and the one polite way it fetches from the web.

Code and data never mix: the code folder (this one) is read-only at run time. Every file the Radar writes lives
under the person's data folder:

    RADAR_KOK    <data>/radar      profile, sources, archive/, durum/ (state)   (required)
    RADAR_VERI   <data>/veri       desk lists; topics live in konular.json      (default: sibling of RADAR_KOK)
    RADAR_RAPOR  <data>/raporlar   dated reports                                (default: sibling of RADAR_KOK)

Fetching: one honest user agent, http(s) only, a size cap, no proxies, no login, no retry around a block.
SSRF guard: loopback, private, link-local, CGNAT, multicast and metadata addresses are refused, checked on the
resolved address at connect time (no DNS rebinding) and again on every redirect hop.
401/403/429 or a challenge page raise ``Blocked`` and the caller writes "could not look" instead of going around it.
"""

from __future__ import annotations

import http.client
import ipaddress
import json
import os
import re
import socket
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

_SHARED = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "packages/shared/src"))
if os.path.isdir(_SHARED) and _SHARED not in sys.path:
    sys.path.insert(0, _SHARED)  # the repository layout; the portable package ships rota_shared beside the app

from rota_shared import json_io  # noqa: E402

CODE = os.path.dirname(os.path.abspath(__file__))
UA = "Ellipix-Radar/0.1 (read-only; +https://getrotahq.com/radar)"
MAX_BYTES = 3 * 1024 * 1024
_CHALLENGE = re.compile(rb"(captcha|cf-chl-|challenge-platform|verify you are human|unusual traffic)", re.I)


class Blocked(Exception):
    """The site said no (login wall, bot check, rate limit). Never worked around."""


class PrivateAddress(ValueError):
    """A local, private or metadata address (or not http/https): the Radar never reads it."""


_LOCAL_NAMES = (".localhost", ".local", ".internal", ".lan", ".home.arpa", ".intranet")


def public_ip(ip: str) -> bool:
    try:
        a = ipaddress.ip_address(ip.split("%", 1)[0])
    except ValueError:
        return False
    if isinstance(a, ipaddress.IPv6Address) and a.ipv4_mapped:
        a = a.ipv4_mapped
    return a.is_global and not a.is_multicast  # is_global is False for private, loopback, link-local, CGNAT


def check_url(url: str, resolve: bool = True) -> None:
    """Raise PrivateAddress unless url is http(s) to a public host (resolve=True also checks what DNS says now)."""
    p = urllib.parse.urlparse(url or "")
    host = (p.hostname or "").rstrip(".").lower()
    if p.scheme not in ("http", "https") or not host:
        raise PrivateAddress("http(s) only")
    if host == "localhost" or host.endswith(_LOCAL_NAMES):
        raise PrivateAddress(host)
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if resolve:
            for info in socket.getaddrinfo(host, p.port or 443, type=socket.SOCK_STREAM):
                if not public_ip(str(info[4][0])):
                    raise PrivateAddress(f"{host} -> {info[4][0]}") from None
        return
    if not public_ip(host):
        raise PrivateAddress(host)


def _connect(address: tuple[str, int], timeout: Any = None, source_address: Any = None) -> socket.socket:
    """socket.create_connection that resolves once and connects only to the public address it checked."""
    host, port = address
    infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    if not infos or any(not public_ip(str(i[4][0])) for i in infos):
        raise PrivateAddress(str(host))
    err: OSError | None = None
    for fam, kind, proto, _, sa in infos:
        s = socket.socket(fam, kind, proto)
        try:
            if isinstance(timeout, (int, float)):
                s.settimeout(timeout)
            if source_address:
                s.bind(source_address)
            s.connect(sa)
            return s
        except OSError as e:
            err = e
            s.close()
    raise err or OSError("no address")


class _Conn(http.client.HTTPConnection):
    def __init__(self, *a: Any, **k: Any) -> None:
        super().__init__(*a, **k)
        self._create_connection = _connect


class _ConnS(http.client.HTTPSConnection):
    def __init__(self, *a: Any, **k: Any) -> None:
        super().__init__(*a, **k)
        self._create_connection = _connect


class _Http(urllib.request.HTTPHandler):
    def http_open(self, req: Any) -> Any:
        return self.do_open(_Conn, req)


class _Https(urllib.request.HTTPSHandler):
    def https_open(self, req: Any) -> Any:
        return self.do_open(_ConnS, req, context=self._context)


class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> Any:
        check_url(newurl, resolve=False)  # scheme and literal address here; the resolved address at connect
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _Http, _Https, _Redirect)


def root() -> str:
    r = os.environ.get("RADAR_KOK", "")
    if not r:
        raise SystemExit("RADAR_KOK is not set: the Radar writes only inside the person's data folder")
    r = os.path.realpath(r)
    if r == CODE or r.startswith(CODE + os.sep):
        raise SystemExit("RADAR_KOK points inside the code folder; refusing to write there")
    return r


def kok(*p: str) -> str:
    return os.path.join(root(), *p)


def veri(*p: str) -> str:
    return os.path.join(os.environ.get("RADAR_VERI") or os.path.join(os.path.dirname(root()), "veri"), *p)


def rapor(*p: str) -> str:
    return os.path.join(os.environ.get("RADAR_RAPOR") or os.path.join(os.path.dirname(root()), "raporlar"), *p)


def read_json(path: str, empty: Any) -> Any:
    # shortcut: a failed read looks empty, and writers other than quick and session can save that back;
    # upgrade: each writer to read_for_write
    try:
        return json.loads(json_io.read_bytes(path).decode("utf-8"))  # parsed outside the lock
    except (OSError, ValueError):
        return empty


def read_for_write(path: str, empty: Any) -> Any:
    """For a read whose result is saved back: only a missing file is empty. A file held or broken raises, so it is never
    overwritten with an empty list and the records with it."""
    try:
        return json.loads(json_io.read_bytes(path).decode("utf-8"))
    except FileNotFoundError:
        return empty


def hesap_ozeni() -> str:
    """The account's care level (Settings > Care) as saved, '' when none; rota_shared.ozen.coz reads it last. A tool
    run outside a data folder (cita_topla by hand) has no account: ''."""
    if not (os.environ.get("RADAR_VERI") or os.environ.get("RADAR_KOK")):
        return ""
    return str(((read_json(veri("ayarlar_v2.json"), {}) or {}).get("yurutucu") or {}).get("ozen") or "")


def write_json(path: str, data: Any) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    json_io.replace(tmp, path)


def append_jsonl(path: str, rows: list[dict[str, Any]]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def messages() -> dict[str, dict[str, str]]:
    return read_json(os.path.join(CODE, "messages.json"), {})


def msg(key: str, lang: str = "tr", **kw: Any) -> str:
    m = messages()
    s = (m.get(lang) or {}).get(key) or (m.get("en") or {}).get(key) or key
    return s.format(**kw) if kw else s


LENS_META = ("$schema", "id", "surum")


def rules() -> dict[str, Any]:
    """rules.json plus one lens file per intent (mercek/N*.json): r["niyet"][id] = the recipe, as before."""
    r = read_json(os.path.join(CODE, "rules.json"), {})
    table = r.setdefault("niyet", {})
    folder = os.path.join(CODE, "mercek")
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        lens = read_json(os.path.join(folder, name), {}) if name.endswith(".json") else {}
        if isinstance(lens, dict) and lens.get("id"):
            table[str(lens["id"])] = {k: v for k, v in lens.items() if k not in LENS_META}
    return r


def fetch(url: str, timeout: float = 20, accept: str = "*/*") -> bytes:
    """GET one public page. Raises Blocked on a refusal; other errors pass through (the collector logs them)."""
    check_url(url, resolve=False)
    headers = {"User-Agent": UA, "Accept": accept, "Accept-Language": "en,tr;q=0.8"}
    req = urllib.request.Request(url, headers=headers)  # noqa: S310 - scheme checked above
    try:
        with OPENER.open(req, timeout=timeout) as r:
            body: bytes = r.read(MAX_BYTES)
    except urllib.error.HTTPError as e:
        if e.code in (401, 402, 403, 429, 451):
            raise Blocked(f"{e.code}") from e
        raise
    if len(body) < 60_000 and _CHALLENGE.search(body[:20_000]) and b"<rss" not in body[:500]:
        raise Blocked("challenge page")
    return body


def fetch_json(url: str, timeout: float = 20) -> Any:
    return json.loads(fetch(url, timeout, "application/json"))


def today() -> str:
    return time.strftime("%Y-%m-%d")


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")
