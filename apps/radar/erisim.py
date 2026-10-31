"""Access router: one URL in, clean text out, along the cheapest path that works (ledger #318 #319 #324 #361 #385 #410).

Order per URL: K1 official/free source -> K2 local fetchers -> K2b headless browser -> K3 the person's own session
-> K4 archive -> K5 paid fallback (only with the person's own key). The first path that gives enough text wins; a
short answer is kept as a fallback while the next path is tried. When nothing reads, the page goes to the own-session
queue (session.enqueue) and the note says what was tried; it never says "could not look".

Local fetchers run as separate processes in a tools interpreter (RADAR_ARAC_PY, or RADAR_PY_<TOOL> per tool,
default this Python), so the Radar itself stays standard library only:
trafilatura (Apache-2.0) page -> text, Crawl4AI (Apache-2.0) pages that need JavaScript, yt-dlp (Unlicense) video
and post metadata, Instaloader (MIT, one post, never a profile), MarkItDown (MIT) PDF / Word / slides.
gallery-dl (GPL-2.0) is not used; AGPL tools are never called (ledger #385, tests/radar/test_erisim.py).

Speed (#420, owner 25 Oct): public pages are read at the tools' own speed, many hosts and pages at once (the
caller's pool, Crawl4AI's own semaphore); tool processes stay warm (one per tool, see Warm), never one per URL. Human
pace is only for the person's own logged-in session (session.limits). A 429 backs that host off (our requests to it
are skipped for a while, the read moves to the next path; the next run retries): correctness, not politeness.
Crawl-delay is a site rule, read as information like TDM (#414), not our pace.

Rules built in, not settings: personal data (e-mail, phone, @handles, Reddit user names, author fields) masked;
LinkedIn never; private and local addresses never (SSRF guard in paths);
logins only in the person's own session or session copy; every text passes gate.check
as untrusted data. Robots and TDM (#414, replaces #324(2)): an AI-bot ban, tdmrep.json or a tdm-reservation /
noai tag does not stop a read; it is written on the scorecard as information ("tdm"). The own-session queue
is only for pages that are really out of reach (login wall, 401/403, CAPTCHA).

Session copy (#410, off by default, one switch): the person's own browser session is read on this computer by a
local process (yt-dlp --cookies-from-browser, or the person's Agent Reach command). The cookie never leaves the
process: we never read, store or return it, only whitelisted fields come back. Read only. Refused in the cloud.

Scorecard: durum/erisim-karnesi.json, per host and path (ok, fail, streak, last error, seconds) plus a cost counter.
A path that failed 3 times in a row (rate limit, timeout and network do not count) moves to the end of that host's
chain for 7 days.
"""

from __future__ import annotations

import atexit
import codecs
import fnmatch
import html as htmllib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from typing import Any

import gate
import paths
import session
from rota_shared import ortam

NEVER = (*session.NEVER, "lnkd.in")
MAX_CRAWL_DELAY = 60
BACKOFF_SECS = 120  # a 429: our own requests to that host are skipped this long; the next path or run tries
BACKING_OFF = "backing off after a 429"
CACHE_SECS, CACHE_BYTES = 600, 32 * 1024 * 1024  # a run reads a page once: the read and the date trace share it
ROBOTS_SECS = 3600
WARM_IDLE = 300  # a warm tool process closes after this many idle seconds
REST_STREAK, REST_DAYS = 3, 7
SOFT = ("HIZ", "ZAMAN", "AG")  # passing errors: they do not send a path to rest
OUT_OF_REACH = ("ENGEL", "GIRIS_ISTER", "CAPTCHA", "HIZ")  # only these send a page to the own-session queue
DOC_EXT = (".pdf", ".docx", ".pptx", ".xlsx", ".doc", ".ppt")
DOC_MAX = 30 * 1024 * 1024
APIFY_USD_PER_PAGE = 0.004  # shortcut: estimate from the public price list, read the real cost from the run when used
AI_BOTS = (
    "gptbot",
    "chatgpt-user",
    "oai-searchbot",
    "claudebot",
    "claude-web",
    "anthropic-ai",
    "ccbot",
    "google-extended",
    "perplexitybot",
    "bytespider",
    "applebot-extended",
    "cohere-ai",
    "meta-externalagent",
    "ellipix",
    "rotahq",  # our bot's name before the rename
)
BROWSERS = ("chrome", "edge", "firefox", "brave")
# Agent Reach: an allowlist, not a blocklist. Only these words may follow the program name; {url} exactly once.
AGENT_REACH_EXE = ("agent-reach", "agent-reach.exe")  # no .cmd/.bat: cmd.exe would parse the page address
AGENT_REACH_ARGS = frozenset({"read", "get", "fetch", "view", "show", "--json", "--markdown", "--text", "{url}"})
SETTINGS = {"oturum_kopyasi": False, "tarayici": "chrome", "searxng": "", "agent_reach": []}

# path: layer. Chains per platform below; the order is the cheapest first.
LAYER = {
    "reddit_rss": "K1",
    "youtube_oembed": "K1",
    "tiktok_oembed": "K1",
    "instagram_embed": "K1",
    "github_api": "K1",
    "sayfa": "K2",
    "belge": "K2",
    "ytdlp": "K2",
    "instaloader": "K2",
    "crawl4ai": "K2b",
    "oturum_kopyasi": "K3",
    "wayback": "K4",
    "archive_ph": "K4",
    "apify": "K5",
}
CHAINS = {
    "reddit": ["reddit_rss", "sayfa", "crawl4ai", "oturum_kopyasi", "wayback", "apify"],
    "youtube": ["youtube_oembed", "ytdlp", "sayfa", "oturum_kopyasi", "wayback", "apify"],
    "tiktok": ["tiktok_oembed", "ytdlp", "crawl4ai", "oturum_kopyasi", "wayback", "apify"],
    "instagram": ["instagram_embed", "ytdlp", "instaloader", "crawl4ai", "oturum_kopyasi", "wayback", "apify"],
    "github": ["github_api", "sayfa", "crawl4ai", "wayback", "apify"],
    "x": ["oturum_kopyasi"],  # README rule: X is never fetched by the scan, only in the person's own session
    "belge": ["belge", "wayback"],
    "*": ["sayfa", "crawl4ai", "oturum_kopyasi", "wayback", "archive_ph", "apify"],
}
NEED = {"youtube": 120, "tiktok": 60, "instagram": 60, "x": 60, "*": 400}  # characters that count as "read"
COOKIE_PLATFORMS = ("youtube", "tiktok", "instagram", "x", "reddit")
DOT = chr(0xB7)

Get = Callable[[str, dict[str, str], "bytes | None"], tuple[int, dict[str, str], bytes]]
Run = Callable[[list[str], "bytes | None", float], str]


class Fail(Exception):
    def __init__(self, kind: str, msg: str = "") -> None:
        super().__init__(f"{kind}: {msg}")
        self.kind, self.msg = kind, msg


# ---------- small helpers ----------
def host_of(url: str) -> str:
    h = (urllib.parse.urlparse(url).hostname or "").lower()
    return re.sub(r"^(www\.|m\.|old\.)", "", h)


def _under(host: str, names: tuple[str, ...] | list[str]) -> bool:
    return any(host == n or host.endswith("." + n) for n in names)


def platform(url: str) -> str:
    h = host_of(url)
    if urllib.parse.urlparse(url).path.lower().endswith(DOC_EXT):
        return "belge"
    for name, hosts in (
        ("reddit", ("reddit.com", "redd.it")),
        ("x", ("x.com", "twitter.com")),
        ("tiktok", ("tiktok.com",)),
        ("youtube", ("youtube.com", "youtu.be")),
        ("instagram", ("instagram.com",)),
        ("github", ("github.com",)),
    ):
        if _under(h, hosts):
            return name
    return "*"


_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_PHONE = re.compile(
    r"(?<![\w/=.-])(?:\+\d{1,3}[\s.-]?)?\(?\d{3,4}\)?[\s.-]\d{3}[\s.-]?\d{2,4}(?:[\s.-]?\d{2})?(?![\w/])"
)
_HANDLE = re.compile(r"(?<![\w.@/])@[A-Za-z_][\w.]{1,29}")
_URLS = re.compile(r"https?://\S+")
_REDDIT_USER_LINK = re.compile(r"(reddit\.com/(?:u|user)/)[\w-]+", re.I)
_REDDIT_USER = re.compile(r"(?<![\w/.])/?u/[A-Za-z0-9_-]{3,20}")


def mask(text: str) -> str:
    """Personal data out (#318): e-mails, phone numbers, @handles. Links are left as they are."""
    keep: list[str] = []

    def hold(m: re.Match[str]) -> str:
        keep.append(m.group(0))
        return f"\x00{len(keep) - 1}\x00"

    t = _REDDIT_USER_LINK.sub(r"\1[ad]", text or "")
    t = _REDDIT_USER.sub("u/[ad]", t)
    t = _URLS.sub(hold, t)
    t = _HANDLE.sub("@[ad]", _PHONE.sub("[tel]", _EMAIL.sub("[e-posta]", t)))
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], t)


def strip_html(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript|template|svg)[^>]*>.*?</\1>", " ", raw)
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", raw))).strip()


def robots(text: str) -> tuple[bool, float]:
    """(explicit AI / TDM objection, crawl delay). A general 'User-agent: *' Disallow is not an objection (#324)."""
    groups: list[tuple[list[str], list[tuple[str, str]]]] = []
    agents: list[str] = []
    rules: list[tuple[str, str]] = []
    for line in (text or "").splitlines():
        k, _, v = line.split("#", 1)[0].partition(":")
        k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            if rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(v.lower())
        elif k in ("allow", "disallow", "crawl-delay") and agents:
            rules.append((k, v))
    if agents:
        groups.append((agents, rules))
    # objection = our own agent shut out, or every AI bot the site names shut out (one bad bot banned is not one)
    blocked: dict[str, bool] = {}
    delay = 0.0
    for ag, rs in groups:
        ai = any(any(b in a for b in AI_BOTS) for a in ag)
        if ai:
            for a in (x for x in ag if any(b in x for b in AI_BOTS)):
                blocked[a] = blocked.get(a, False) or ("disallow", "/") in rs
        if ai or "*" in ag:
            for k, v in rs:
                if k == "crawl-delay":
                    try:
                        delay = max(delay, float(v))
                    except ValueError:
                        pass
    ours = any(v for a, v in blocked.items() if "ellipix" in a or "rotahq" in a)
    return ours or (bool(blocked) and all(blocked.values())), min(delay, MAX_CRAWL_DELAY)


def tdmrep(text: str) -> list[str]:
    """W3C TDMRep /.well-known/tdmrep.json: the path patterns with tdm-reservation 1."""
    try:
        rows = json.loads(text)
    except ValueError:
        return []
    out = []
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict) and str(r.get("tdm-reservation", "")) == "1":
            loc = str(r.get("location") or "/*")
            out.append(loc if loc.startswith("/") else "/" + loc)
    return out


def tdm_objection(headers: dict[str, str], body: str) -> bool:
    if headers.get("tdm-reservation", "").strip() == "1" or "noai" in headers.get("x-robots-tag", "").lower():
        return True
    head = body[:60_000]
    for m in re.finditer(r"<meta\s[^>]*>", head, re.I):
        tag = m.group(0).lower()
        if 'name="tdm-reservation"' in tag and 'content="1"' in tag:
            return True
        if 'name="robots"' in tag and re.search(r'content="[^"]*\bnoai\b', tag):
            return True
    return False


def classify(e: BaseException) -> tuple[str, str]:
    if isinstance(e, Fail):
        return e.kind, e.msg[:120]
    if isinstance(e, paths.PrivateAddress):
        return "YASAK", f"private address {e}"[:120]
    if isinstance(e, paths.Blocked):
        s = str(e)
        return ("HIZ" if s == "429" else "GIRIS_ISTER" if s == "401" else "CAPTCHA" if "challenge" in s else "ENGEL"), s
    if isinstance(e, urllib.error.HTTPError):
        c = e.code
        kind = "YOK" if c in (404, 410) else "HIZ" if c == 429 else "GIRIS_ISTER" if c == 401 else "ENGEL"
        return (kind if c < 500 else "AG"), f"HTTP {c}"
    if isinstance(e, (TimeoutError, subprocess.TimeoutExpired)):
        return "ZAMAN", "timeout"
    text = str(getattr(e, "reason", "") or e)
    for pat, kind in (
        (r"captcha|verify you are human|are you a human", "CAPTCHA"),
        (r"\b429\b|too many requests|rate.?limit", "HIZ"),
        (r"log ?in|sign ?in|cookies .*needed|fresh cookies|\b401\b", "GIRIS_ISTER"),
        (r"\b40[03]\b|forbidden|blocked", "ENGEL"),
        (r"\b404\b|not found|does not exist|unavailable|private", "YOK"),
        (r"timed? ?out", "ZAMAN"),
        (r"No module named|not recognized|cannot find|FileNotFoundError", "ARAC_YOK"),
    ):
        if re.search(pat, text, re.I):
            return kind, text[:120]
    if isinstance(e, OSError):
        return "AG", text[:120]
    return "BOZUK", f"{type(e).__name__}: {text[:100]}"


# ---------- settings (the person's, one switch for the session copy) ----------
def settings() -> dict[str, Any]:
    s = {**SETTINGS, **paths.read_json(paths.kok("durum", "erisim-ayar.json"), {})}
    return {k: s[k] for k in SETTINGS}


def _read_only(cmd: list[str]) -> bool:
    if not cmd or not all(isinstance(c, str) for c in cmd):
        return False
    exe = os.path.basename(cmd[0]).lower()
    return exe in AGENT_REACH_EXE and cmd.count("{url}") == 1 and all(c in AGENT_REACH_ARGS for c in cmd[1:])


def set_settings(req: dict[str, Any]) -> dict[str, Any]:
    s = settings()
    if "oturum_kopyasi" in req:
        s["oturum_kopyasi"] = bool(req["oturum_kopyasi"])
    if "tarayici" in req:
        if req["tarayici"] not in BROWSERS:
            raise ValueError("tarayici")
        s["tarayici"] = req["tarayici"]
    if "searxng" in req:
        a = str(req["searxng"] or "").strip().rstrip("/")
        if a and not a.startswith(("http://", "https://")):
            raise ValueError("searxng")
        s["searxng"] = a
    if "agent_reach" in req:
        cmd = [str(c) for c in (req["agent_reach"] or [])]
        if cmd and not _read_only(cmd):
            raise ValueError("agent_reach")  # allowlisted read commands only, with the page as {url}
        s["agent_reach"] = cmd
    paths.write_json(paths.kok("durum", "erisim-ayar.json"), s)
    return s


def in_cloud() -> bool:
    return os.environ.get("RADAR_BULUT", "") == "1"  # the cloud night scan sets this; no session copy there


# ---------- the default web and process runners ----------
def http_get(url: str, headers: dict[str, str], data: bytes | None = None) -> tuple[int, dict[str, str], bytes]:
    paths.check_url(url, resolve=False)  # the resolved address is checked again at connect (paths.OPENER)
    h = {"User-Agent": paths.UA, "Accept": "*/*", "Accept-Language": "en,tr;q=0.8", **headers}
    req = urllib.request.Request(url, data=data, headers=h, method="POST" if data else "GET")  # noqa: S310
    limit = DOC_MAX if platform(url) == "belge" else paths.MAX_BYTES
    try:
        with paths.OPENER.open(req, timeout=30) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read(limit)
    except urllib.error.HTTPError as e:
        if e.code in (401, 402, 403, 429, 451):
            raise paths.Blocked(str(e.code)) from e
        raise


def run_tool(cmd: list[str], stdin: bytes | None, timeout: float) -> str:
    env = ortam.temiz()  # d9: an allowlist (rota_shared.ortam): no key or token of this process reaches a tool
    r = subprocess.run(cmd, input=stdin, capture_output=True, timeout=timeout, check=False, env=env)  # noqa: S603
    out, err = r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    if r.returncode != 0:
        raise Fail(classify(Exception(err[-400:] or out[-200:]))[0], (err.strip().splitlines() or ["exit"])[-1][:120])
    return out


def tool_python(tool: str) -> str:
    return os.environ.get(f"RADAR_PY_{tool.upper()}") or os.environ.get("RADAR_ARAC_PY") or sys.executable


TRAFILATURA = (
    "import sys,trafilatura\n"
    "h=sys.stdin.buffer.read().decode('utf-8','replace')\n"
    "t=trafilatura.extract(h,favor_recall=True,include_comments=False) or ''\n"
    "sys.stdout.buffer.write(t.encode('utf-8'))\n"
)
MARKITDOWN = (
    "import sys\nfrom markitdown import MarkItDown\n"
    "sys.stdout.buffer.write(MarkItDown().convert(sys.argv[1]).text_content.encode('utf-8'))\n"
)
INSTALOADER = (  # one post by its code; Profile is never touched
    "import sys,json,instaloader\n"
    "L=instaloader.Instaloader(download_pictures=False,download_videos=False,save_metadata=False,quiet=True)\n"
    "p=instaloader.Post.from_shortcode(L.context,sys.argv[1])\n"
    "print(json.dumps({'caption':p.caption or '','likes':p.likes,'comments':p.comments,"
    "'date':p.date_utc.date().isoformat()}))\n"
)
# Windows asks "allow network access?" when a process binds a non-loopback address. Playwright drives the browser
# over a pipe (dedicated mode, no --remote-debugging-port); these flags stop the UDP binds the browser makes on its
# own: QUIC (HTTP/3), the media router's mDNS/SSDP discovery and WebRTC peer sockets. Self-check: olcum/dinleme.py.
NO_LISTEN = (
    "--disable-quic",
    "--disable-features=MediaRouter,DialMediaRouteProvider,GlobalMediaControlsCastStartStop",
    "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
    "--webrtc-ip-handling-policy=disable_non_proxied_udp",
    "--disable-background-networking",
)
CRAWL4AI = (  # rendered HTML after the page's own JavaScript ran; text is taken out by trafilatura afterwards
    "import asyncio,sys\n"
    "from crawl4ai import AsyncWebCrawler,BrowserConfig,CrawlerRunConfig\n"
    "import ipaddress,socket,urllib.parse\n"
    "def ok(u):\n"
    " h=urllib.parse.urlparse(u).hostname or ''\n"
    " if urllib.parse.urlparse(u).scheme not in ('http','https','data','blob'): return False\n"
    " if not h: return True\n"
    " try: ips=[i[4][0] for i in socket.getaddrinfo(h,443)]\n"
    " except OSError: return False\n"
    " for ip in ips:\n"
    "  a=ipaddress.ip_address(ip.split('%')[0]); a=getattr(a,'ipv4_mapped',None) or a\n"
    "  if not a.is_global or a.is_multicast: return False\n"
    " return True\n"
    "async def guard(route,request):\n"
    " await (route.continue_() if ok(request.url) else route.abort())\n"
    "async def hook(page,context,**kw):\n"
    " await context.route('**/*',guard)\n"
    " return page\n"
    f"NO_LISTEN={list(NO_LISTEN)!r}\n"
    "async def m(u):\n"
    " c=AsyncWebCrawler(config=BrowserConfig(headless=True,verbose=False,user_agent=sys.argv[2],"
    "browser_mode='dedicated',use_managed_browser=False,extra_args=NO_LISTEN))\n"
    " c.crawler_strategy.set_hook('on_page_context_created',hook)\n"
    " async with c:\n"
    "  r=await c.arun(u,config=CrawlerRunConfig(delay_before_return_html=3,page_timeout=60000,verbose=False))\n"
    "  if not r.success: raise SystemExit('crawl failed: '+str(r.error_message)[:200])\n"
    "  sys.stdout.buffer.write(b'\\x00RESULT\\x00'+(r.html or '').encode('utf-8'))\n"
    "if sys.platform=='win32': asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())\n"
    "asyncio.run(m(sys.argv[1]))\n"
)
# ---------- warm tool processes (#420): one per tool, started once, many pages; never a process per URL
# Frames both ways: 4-byte big-endian length + JSON. Requests {id, in}; answers {id, out} or {id, err}. Frame id 0 is
# the start-up answer ("ready" or the import error). Our stdout carries frames only: the tool's prints go to stderr.
WARM_IO = (
    "import sys,json,struct,threading\n"
    "I,O=sys.stdin.buffer,sys.stdout.buffer\n"
    "sys.stdout=sys.stderr\n"
    "W=threading.Lock()\n"
    "def send(d):\n"
    " b=json.dumps(d).encode('utf-8')\n"
    " with W: O.write(struct.pack('>I',len(b))+b); O.flush()\n"
    "def recv():\n"
    " h=I.read(4)\n"
    " if len(h)<4: return None\n"
    " b=I.read(struct.unpack('>I',h)[0])\n"
    " return json.loads(b) if b else None\n"
)
WARM_LOOP = (  # handle(text) -> text, each request on its own thread: a 20 MB PDF does not hold up a small page
    "def one(r):\n"
    " try: send({'id':r['id'],'out':handle(r['in'])})\n"
    " except BaseException as e: send({'id':r['id'],'err':repr(e)[-400:]})\n"
    "while True:\n"
    " r=recv()\n"
    " if r is None: break\n"
    " threading.Thread(target=one,args=(r,),daemon=True).start()\n"
)
TRAFILATURA_WARM = (
    WARM_IO + "try:\n import trafilatura\nexcept BaseException as e:\n send({'id':0,'err':repr(e)}); raise SystemExit\n"
    "send({'id':0,'out':'ready'})\n"
    "def handle(h): return trafilatura.extract(h,favor_recall=True,include_comments=False) or ''\n" + WARM_LOOP
)
MARKITDOWN_WARM = (
    WARM_IO + "try:\n from markitdown import MarkItDown\n M=MarkItDown()\n"
    "except BaseException as e:\n send({'id':0,'err':repr(e)}); raise SystemExit\n"
    "send({'id':0,'out':'ready'})\n"
    "def handle(f): return M.convert(f).text_content\n" + WARM_LOOP
)
CRAWL4AI_WARM = (  # one browser; pages run side by side up to Crawl4AI's own semaphore_count (its default)
    WARM_IO + CRAWL4AI.split("async def m(u):")[0] + "async def main():\n"
    " try:\n"
    "  c=AsyncWebCrawler(config=BrowserConfig(headless=True,verbose=False,user_agent=sys.argv[1],"
    "browser_mode='dedicated',use_managed_browser=False,extra_args=NO_LISTEN))\n"
    "  c.crawler_strategy.set_hook('on_page_context_created',hook)\n"
    "  await c.start()\n"
    " except BaseException as e:\n"
    "  send({'id':0,'err':repr(e)}); return\n"
    " send({'id':0,'out':'ready'})\n"
    " gate=asyncio.Semaphore(CrawlerRunConfig().semaphore_count)\n"
    " async def one(r):\n"
    "  async with gate:\n"
    "   try:\n"
    "    x=await c.arun(r['in'],config=CrawlerRunConfig(delay_before_return_html=3,page_timeout=60000,verbose=False))\n"
    "    send({'id':r['id'],'out':x.html or ''} if x.success else "
    "{'id':r['id'],'err':'crawl failed: '+str(x.error_message)[:200]})\n"
    "   except BaseException as e: send({'id':r['id'],'err':repr(e)[-400:]})\n"
    " loop=asyncio.get_running_loop(); jobs=set()\n"
    " while True:\n"
    "  r=await loop.run_in_executor(None,recv)\n"
    "  if r is None: break\n"
    "  t=asyncio.create_task(one(r)); jobs.add(t); t.add_done_callback(jobs.discard)\n"
    " await c.close()\n"
    "if sys.platform=='win32': asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())\n"
    "asyncio.run(main())\n"
)


class Warm:
    """One long-lived tool process. Many threads may call at once; answers are matched by id. A timeout fails only
    that call (the tool keeps its own page limit); a process that dies fails what was waiting and is started again
    on the next call."""

    def __init__(self, cmd: list[str], start_secs: float = 120) -> None:
        self.cmd, self.start_secs = cmd, start_secs
        self.proc: subprocess.Popen[bytes] | None = None
        self.lock = threading.Lock()
        self.wait: dict[int, list[Any]] = {}  # id -> [event, answer]
        self.next_id = 0
        self.used = 0.0
        self.broken: Fail | None = None  # a missing tool stays missing for this process: no restart per page

    def _start(self) -> None:
        env = ortam.temiz()  # d9: an allowlist (rota_shared.ortam): no key or token of this process reaches a tool
        try:
            proc = subprocess.Popen(  # noqa: S603 - our own script, list form, no shell
                self.cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env
            )
        except OSError as e:
            self.broken = Fail(*classify(e))
            raise self.broken from e
        self.proc, self.next_id = proc, 0
        ready = [threading.Event(), None]
        self.wait = {0: ready}
        threading.Thread(target=self._reader, args=(proc, self.wait), daemon=True).start()
        if not ready[0].wait(self.start_secs):
            self.close()
            raise Fail("ZAMAN", "tool start")
        if "err" in (ready[1] or {"err": "exit"}):
            self.close()
            kind, msg = classify(Exception(str((ready[1] or {}).get("err", "exit"))))
            if kind == "ARAC_YOK":
                self.broken = Fail(kind, msg)
            raise Fail(kind, msg)

    def _reader(self, proc: subprocess.Popen[bytes], wait: dict[int, list[Any]]) -> None:
        out = proc.stdout
        while out:
            head = out.read(4)
            if len(head) < 4:
                break
            try:
                msg = json.loads(out.read(int.from_bytes(head, "big")))
            except ValueError:
                break
            slot = wait.pop(int(msg.get("id", -1)), None)
            if slot:
                slot[1] = msg
                slot[0].set()
        for slot in list(wait.values()):  # the process is gone: nobody waits for ever
            slot[0].set()

    def call(self, text: str, secs: float) -> str:
        if self.broken:
            raise self.broken
        with self.lock:
            if self.proc is None or self.proc.poll() is not None:
                self._start()
            self.next_id += 1
            rid, slot = self.next_id, [threading.Event(), None]
            self.wait[rid] = slot
            b = json.dumps({"id": rid, "in": text}).encode("utf-8")
            try:
                assert self.proc and self.proc.stdin  # noqa: S101 - started just above
                self.proc.stdin.write(len(b).to_bytes(4, "big") + b)
                self.proc.stdin.flush()
            except OSError as e:
                self.wait.pop(rid, None)
                raise Fail("ARAC_YOK" if self.broken else "BOZUK", f"tool pipe: {e}"[:120]) from e
        done = slot[0].wait(secs)
        self.used = time.time()
        self.wait.pop(rid, None)
        if not done:
            raise Fail("ZAMAN", "timeout")
        ans = slot[1]
        if not ans:
            raise Fail("BOZUK", "tool process ended")
        if "err" in ans:
            raise Fail(classify(Exception(str(ans["err"])))[0], str(ans["err"])[-120:])
        return str(ans.get("out") or "")

    def close(self) -> None:
        p, self.proc = self.proc, None
        if p and p.poll() is None:
            try:
                if p.stdin:
                    p.stdin.close()  # the loop ends on end of input; the browser closes itself
                p.wait(10)
            except (OSError, subprocess.TimeoutExpired):
                p.kill()

    def close_if_idle(self) -> None:
        if not self.wait and self.used and time.time() - self.used > WARM_IDLE:
            with self.lock:
                self.close()


_WARM: dict[str, Warm] = {}
_WARM_LOCK = threading.Lock()


def warm(tool: str, script: str, *args: str) -> Warm:
    with _WARM_LOCK:
        if tool not in _WARM:
            _WARM[tool] = Warm([tool_python(tool), "-I", "-c", script, *args])
            if len(_WARM) == 1:
                threading.Thread(target=_idle_watch, daemon=True).start()
        return _WARM[tool]


def _idle_watch() -> None:
    while True:
        time.sleep(WARM_IDLE / 5)
        for w in list(_WARM.values()):
            w.close_if_idle()


@atexit.register
def close_warm() -> None:
    for w in list(_WARM.values()):
        w.close()


YTDLP_KEEP = ("title", "description", "upload_date", "view_count", "like_count", "comment_count", "duration")


def _video_text(info: dict[str, Any]) -> str:
    """Only whitelisted fields: no uploader names, no http_headers or cookies from yt-dlp's dump."""
    k = {f: info.get(f) for f in YTDLP_KEEP if info.get(f) not in (None, "")}
    counts = ", ".join(f"{f}: {k[f]}" for f in ("view_count", "like_count", "comment_count", "upload_date") if f in k)
    return "\n\n".join(x for x in (str(k.get("title", "")), str(k.get("description", "")), counts) if x)


def _caption_url(info: dict[str, Any]) -> str:
    """The words of a video, the person's own subtitles first; the automatic list holds a translation in every language,
    so the spoken one ("-orig") comes before them."""
    lang = str(info.get("language") or "")
    for pool in (info.get("subtitles") or {}, info.get("automatic_captions") or {}):
        names = [lang + "-orig", lang, "tr", "en"] + [k for k in pool if k.endswith("-orig")]
        for name in names:
            for track in pool.get(name) or []:
                if track.get("ext") == "json3" and track.get("url"):
                    return str(track["url"])
    return ""


def _caption_text(raw: bytes) -> str:
    events = json.loads(raw.decode("utf-8", "replace")).get("events") or []
    return " ".join("".join(s.get("utf8", "") for e in events for s in e.get("segs") or []).split())


# ---------- the router ----------
class Router:
    def __init__(
        self,
        get: Get = http_get,
        run: Run = run_tool,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.time,
        apify_key: str | None = None,
        fetch: Callable[[str], bytes] | None = None,
    ) -> None:
        if fetch is not None and fetch is not paths.fetch:  # a test web: no tools, no waits, no DNS
            get = _fetch_get(fetch)
            run, sleep = _no_tools, _no_sleep
        self.real = get is http_get
        self.transport: Any = fetch if fetch is not None else get  # caches are shared per transport
        self.get, self.run, self.sleep, self.clock = get, run, sleep, clock
        self._tl = threading.local()
        self._lock = threading.RLock()  # the scorecard: many reads of one run write it
        self._backoff: dict[str, float] = {}
        self.apify_key = apify_key if apify_key is not None else os.environ.get("RADAR_APIFY_ANAHTAR", "")
        self.card = paths.read_json(paths.kok("durum", "erisim-karnesi.json"), {})
        self.card.setdefault("siteler", {})
        self.card.setdefault("maliyet", {})

    # --- last page and TDM flag of the read running in this thread (one router serves a pool of reads)
    @property
    def last_html(self) -> str:
        return getattr(self._tl, "html", "")

    @last_html.setter
    def last_html(self, v: str) -> None:
        self._tl.html = v

    @property
    def tdm_seen(self) -> bool:
        return getattr(self._tl, "tdm", False)

    @tdm_seen.setter
    def tdm_seen(self, v: bool) -> None:
        self._tl.tdm = v

    # --- pace: ONLY the person's own logged-in session (#318, #420). Per host, one at a time, daily cap.
    def pace(self, host: str, gap: float, daily: int) -> None:
        if _under(host, NEVER):
            raise Fail("YASAK", "LinkedIn")
        with _host_lock(host):  # held through the wait: two reads of one site never overlap
            f = paths.kok("durum", "erisim-hiz.json")
            with _STATE:
                s = paths.read_json(f, {}).get(host, {})
            day = time.strftime("%Y-%m-%d", time.localtime(self.clock()))
            if s.get("gun") != day:
                s = {"gun": day, "sayi": 0, "son": s.get("son", 0)}
            if s["sayi"] >= daily:
                raise Fail("TAVAN", f"{host} {daily}/day")
            wait = gap - (self.clock() - s.get("son", 0))
            if wait > 0:
                self.sleep(wait)
            s["son"], s["sayi"] = self.clock(), s["sayi"] + 1
            with _STATE:
                state = paths.read_json(f, {})
                state[host] = s
                paths.write_json(f, state)

    def fetch(self, url: str, headers: dict[str, str] | None = None, data: bytes | None = None) -> tuple[dict, bytes]:
        host = host_of(url)
        if _under(host, NEVER):
            raise Fail("YASAK", "LinkedIn")
        if self._backoff.get(host, 0.0) > self.clock():  # this host said 429 to a read of this run
            raise Fail("HIZ", BACKING_OFF)
        key = (self.transport, url)
        if data is None:
            with _CACHE_LOCK:
                hit = _CACHE.get(key)
            if hit and self.clock() - hit[0] < CACHE_SECS:
                return hit[1], hit[2]
        try:
            _, h, body = self.get(url, headers or {}, data)
        except (paths.Blocked, urllib.error.HTTPError) as e:
            if classify(e)[0] == "HIZ":
                self._backoff[host] = self.clock() + BACKOFF_SECS
            raise
        if data is None:
            with _CACHE_LOCK:
                _CACHE.pop(key, None)
                _CACHE[key] = (self.clock(), h, body)
                while sum(len(v[2]) for v in _CACHE.values()) > CACHE_BYTES and len(_CACHE) > 1:
                    _CACHE.pop(next(iter(_CACHE)))  # oldest first: a 30 MB document never pins memory
        return h, body

    def _tool(self, tool: str, script: str, warm_script: str, arg: str, payload: bytes | None, secs: float) -> str:
        """A warm process per tool on the real runner; the injected runner (tests) gets the one-shot script."""
        if self.run is run_tool:
            return warm(tool, warm_script).call(arg if payload is None else payload.decode("utf-8"), secs)
        return self.run([tool_python(tool), "-I", "-c", script, *([arg] if payload is None else [])], payload, secs)

    def text_of_html(self, raw: str) -> str:
        try:
            out = self._tool("trafilatura", TRAFILATURA, TRAFILATURA_WARM, "", raw.encode("utf-8"), 90)
        except Fail as e:
            if e.kind != "ARAC_YOK":
                raise
            out = ""
        return out.strip() or strip_html(raw)

    def robots_for(self, url: str) -> tuple[bool, float]:
        """(reservation for this URL, crawl delay) from robots.txt and /.well-known/tdmrep.json, read once per host
        and transport. Both are information for the scorecard (#414, #420), never a stop and never our pace."""
        p = urllib.parse.urlparse(url)
        key = (self.transport, host_of(url))
        with _CACHE_LOCK:
            known = _ROBOTS.get(key)
        if not known or self.clock() - known[0] > ROBOTS_SECS:
            try:
                _, body = self.fetch(f"{p.scheme}://{p.netloc}/robots.txt")
                rb = robots(body.decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001 - no robots.txt (or it refused us) is not an objection
                rb = (False, 0.0)
            try:
                _, body = self.fetch(f"{p.scheme}://{p.netloc}/.well-known/tdmrep.json")
                td = tdmrep(body.decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001 - no tdmrep.json: no reservation
                td = []
            known = (self.clock(), rb, td)
            with _CACHE_LOCK:
                _ROBOTS[key] = known
        reserved = any(fnmatch.fnmatchcase(p.path or "/", loc) for loc in known[2])
        objection, delay = known[1]
        return objection or reserved, delay

    # --- paths: each returns text or raises Fail / an HTTP error
    def p_reddit_rss(self, url: str) -> str:
        m = re.search(r"/r/([^/]+)/comments/([a-z0-9]+)", url)
        if not m:
            raise Fail("YOK", "not a post link")
        _, body = self.fetch(f"https://www.reddit.com/r/{m.group(1)}/comments/{m.group(2)}/.rss?sort=top&limit=50")
        parts = re.findall(r"<(?:title|content)[^>]*>(.*?)</(?:title|content)>", body.decode("utf-8", "replace"), re.S)
        return "\n\n".join(strip_html(htmllib.unescape(x)) for x in parts if x.strip())

    def _oembed(self, endpoint: str, url: str) -> str:
        _, body = self.fetch(endpoint + urllib.parse.quote(url, safe=""))
        d = json.loads(body)
        return str(d.get("title") or "")

    def p_youtube_oembed(self, url: str) -> str:
        return self._oembed("https://www.youtube.com/oembed?format=json&url=", url)

    def p_tiktok_oembed(self, url: str) -> str:
        return self._oembed("https://www.tiktok.com/oembed?url=", url)

    def p_instagram_embed(self, url: str) -> str:
        code = _ig_code(url)
        _, body = self.fetch(f"https://www.instagram.com/p/{code}/embed/captioned/")
        raw = body.decode("utf-8", "replace")
        m = re.search(r'<div class="Caption">(.*?)<div class="CaptionComments"', raw, re.S)
        if not m:
            raise Fail("GIRIS_ISTER" if "login" in raw.lower() else "BOS", "no caption in embed")
        return strip_html(re.sub(r'<a class="CaptionUsername".*?</a>', " ", m.group(1), flags=re.S))

    def p_github_api(self, url: str) -> str:
        m = re.match(r"/([\w.-]+)/([\w.-]+)", urllib.parse.urlparse(url).path)
        if not m:
            raise Fail("YOK", "not a repository")
        base = f"https://api.github.com/repos/{m.group(1)}/{m.group(2)}"
        _, meta = self.fetch(base, {"Accept": "application/vnd.github+json"})
        d = json.loads(meta)
        _, readme = self.fetch(base + "/readme", {"Accept": "application/vnd.github.raw"})
        head = f"{d.get('full_name', '')}: {d.get('description') or ''} (stars {d.get('stargazers_count', 0)})"
        return head + "\n\n" + readme.decode("utf-8", "replace")

    def p_sayfa(self, url: str) -> str:
        h, body = self.fetch(url, {"Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
        ctype = h.get("content-type", "")
        if "pdf" in ctype or "officedocument" in ctype or body[:4] in (b"%PDF", b"PK\x03\x04"):
            return self._doc(body, url)
        raw = body.decode(_charset(ctype), "replace")
        self.last_html = raw
        self.tdm_seen = self.tdm_seen or tdm_objection(h, raw)
        if len(body) < 60_000 and re.search(r"captcha|cf-chl-|verify you are human", raw[:20_000], re.I):
            raise Fail("CAPTCHA", "challenge page")
        return self.text_of_html(raw)

    def _doc(self, body: bytes, url: str) -> str:
        ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower() or ".pdf"
        with tempfile.TemporaryDirectory(prefix="radar-belge-") as d:
            f = os.path.join(d, "belge" + (ext if ext in DOC_EXT else ".pdf"))
            with open(f, "wb") as out:
                out.write(body)
            return self._tool("markitdown", MARKITDOWN, MARKITDOWN_WARM, f, None, 180)

    def p_belge(self, url: str) -> str:
        _, body = self.fetch(url)
        return self._doc(body, url)

    def p_ytdlp(self, url: str, cookies: str = "") -> str:
        self._tool_url(url)
        cmd = [tool_python("yt_dlp"), "-I", "-m", "yt_dlp", "--skip-download", "--dump-json", "--no-warnings"]
        cmd += ["--no-playlist", "--ignore-config"] + (["--cookies-from-browser", cookies] if cookies else []) + [url]
        out = self.run(cmd, None, 120)
        info = json.loads(out.strip().splitlines()[-1])
        text, url = _video_text(info), _caption_url(info)
        try:  # a tool named only out loud is in no description
            said = _caption_text(self.fetch(url)[1]) if url else ""
        except (Fail, OSError, ValueError, paths.Blocked):  # no words: the video is still read
            said = ""
        return f"{text}\n\n{said}" if said else text

    def p_instaloader(self, url: str) -> str:
        self._tool_url(url)
        d = json.loads(self.run([tool_python("instaloader"), "-I", "-c", INSTALOADER, _ig_code(url)], None, 90))
        return f"{d['caption']}\n\nlikes: {d['likes']}, comments: {d['comments']}, date: {d['date']}"

    def p_crawl4ai(self, url: str) -> str:
        self._tool_url(url)
        if self.run is run_tool:
            raw = warm("crawl4ai", CRAWL4AI_WARM, paths.UA).call(url, 150)
        else:
            raw = self.run([tool_python("crawl4ai"), "-I", "-c", CRAWL4AI, url, paths.UA], None, 150)
            raw = raw.split("\x00RESULT\x00", 1)[-1]
        self.tdm_seen = self.tdm_seen or tdm_objection({}, raw)
        return self.text_of_html(raw)

    def _tool_url(self, url: str) -> None:
        if self.real:
            paths.check_url(url)  # a tool fetches by itself: resolve and refuse private addresses first

    def p_oturum_kopyasi(self, url: str) -> str:
        s = settings()
        if not s["oturum_kopyasi"]:
            raise Fail("KAPALI", "session copy is off")
        if in_cloud():
            raise Fail("KAPALI", "never in the cloud")
        daily, gap = session.limits(host_of(url))
        self.pace(host_of(url), gap=gap, daily=daily)  # the person's own-session pace, not the machine pace
        self._tool_url(url)
        if s["agent_reach"] and _read_only(s["agent_reach"]):
            return self.run([url if c == "{url}" else c for c in s["agent_reach"]], None, 180)
        if platform(url) in COOKIE_PLATFORMS:
            return self.p_ytdlp(url, cookies=s["tarayici"])
        raise Fail("KAPALI", "no session reader for this site")

    def p_wayback(self, url: str) -> str:
        _, body = self.fetch("https://archive.org/wayback/available?url=" + urllib.parse.quote(url, safe=""))
        snap = (json.loads(body).get("archived_snapshots") or {}).get("closest") or {}
        if not snap.get("available"):
            raise Fail("YOK", "no archive copy")
        raw_url = re.sub(r"/web/(\d+)/", r"/web/\1id_/", snap["url"]).replace("http://", "https://", 1)
        h, page = self.fetch(raw_url)
        ctype = h.get("content-type", "")
        if platform(url) == "belge" or "pdf" in ctype:
            text = self._doc(page, url)
        else:
            text = self.text_of_html(page.decode(_charset(ctype), "replace"))
        return f"[archive copy {snap.get('timestamp', '')[:8]}] {text}"

    def p_archive_ph(self, url: str) -> str:
        h, body = self.fetch("https://archive.ph/newest/" + url)
        raw = body.decode(_charset(h.get("content-type", "")), "replace")
        if re.search(r"captcha|g-recaptcha", raw[:30_000], re.I):
            raise Fail("CAPTCHA", "archive.ph check")
        return "[archive copy archive.ph] " + self.text_of_html(raw)

    def p_apify(self, url: str) -> str:
        if not self.apify_key:
            raise Fail("KAPALI", "no Apify key of the person")
        body = json.dumps({"startUrls": [{"url": url}], "maxCrawlPages": 1}).encode()
        endpoint = "https://api.apify.com/v2/acts/apify~website-content-crawler/run-sync-get-dataset-items"
        _, out = self.fetch(
            endpoint, {"Authorization": f"Bearer {self.apify_key}", "Content-Type": "application/json"}, body
        )
        cost = self.card["maliyet"]
        cost["apify_sayfa"] = cost.get("apify_sayfa", 0) + 1
        cost["usd_tahmin"] = round(cost.get("usd_tahmin", 0.0) + APIFY_USD_PER_PAGE, 4)
        rows = json.loads(out)
        return str((rows[0] if rows else {}).get("text") or "")

    # --- scorecard
    def _score(self, host: str, path: str, kind: str, msg: str, secs: float) -> None:
        with self._lock:
            self._score_locked(host, path, kind, msg, secs)

    def _score_locked(self, host: str, path: str, kind: str, msg: str, secs: float) -> None:
        site = self.card["siteler"].setdefault(host, {"yollar": {}})
        s = site["yollar"].setdefault(path, {"ok": 0, "hata": 0, "ardisik": 0})
        s["son"], s["sure_sn"] = paths.now(), round(secs, 1)
        if kind == "TAMAM":
            s["ok"] += 1
            s["ardisik"] = 0
            site["son_yol"] = path
        else:
            s["hata"] += 1
            s["son_hata"] = f"{kind} {msg}"[:140]
            if kind not in SOFT:
                s["ardisik"] += 1
        layer = self.card["maliyet"].setdefault("istek", {})
        layer[LAYER[path]] = layer.get(LAYER[path], 0) + 1

    def chain(self, url: str) -> list[str]:
        order = list(CHAINS.get(platform(url), CHAINS["*"]))
        seen = self.card["siteler"].get(host_of(url), {}).get("yollar", {})

        def resting(p: str) -> bool:
            s = seen.get(p, {})
            if s.get("ardisik", 0) < REST_STREAK:
                return False
            try:
                age = self.clock() - time.mktime(time.strptime(s["son"], "%Y-%m-%dT%H:%M:%S"))
            except (KeyError, ValueError):
                return False
            return age < REST_DAYS * 86400

        return [p for p in order if not resting(p)] + [p for p in order if resting(p)]

    def save(self) -> None:
        with self._lock:
            paths.write_json(paths.kok("durum", "erisim-karnesi.json"), self.card)

    def read(self, url: str, what: str = "", lang: str = "tr") -> dict[str, Any]:
        """-> {ok, metin, yol, katman, iz: [[path, kind, msg]], not, guvenlik, kuyruk, sure_sn}. Never raises."""
        start, trail = self.clock(), []
        host = host_of(url)
        out: dict[str, Any] = {"url": url, "ok": False, "metin": "", "yol": None, "katman": None, "kuyruk": False}
        try:
            paths.check_url(url, resolve=self.real)
        except (paths.PrivateAddress, OSError) as e:  # never read, never queued (SSRF guard)
            return {
                **out,
                "iz": [["-", "YASAK", str(e)[:80]]],
                "not": "private, local or unknown address: never read",
                "guvenlik": "temiz",
            }
        if _under(host, NEVER):
            return {
                **out,
                "iz": [["-", "YASAK", "LinkedIn"]],
                "not": "LinkedIn is never read (#318)",
                "guvenlik": "temiz",
            }
        need = NEED.get(platform(url), NEED["*"])
        best, best_path = "", None
        self.tdm_seen, self.last_html = False, ""
        for p in self.chain(url):
            if LAYER[p] != "K1":
                self.tdm_seen = self.robots_for(url)[0] or self.tdm_seen  # information only (#414)
            t0 = self.clock()
            try:
                text = mask(getattr(self, "p_" + p)(url).strip())
            except Exception as e:  # noqa: BLE001 - every failure is a row in the trail, never a crash
                kind, msg = classify(e)
                trail.append([p, kind, msg])
                if kind not in ("KAPALI", "ARAC_YOK", "TAVAN", "YASAK") and msg != BACKING_OFF:
                    self._score(host, p, kind, msg, self.clock() - t0)  # those are not tries: no score
                continue
            self._score(host, p, "TAMAM", "", self.clock() - t0)
            trail.append([p, "TAMAM" if len(text) >= need else "KISA", str(len(text))])
            if len(text) > len(best):
                best, best_path = text, p
            if len(best) >= need:
                break
        verdict = gate.check(best) if best else {"karar": "temiz"}
        out["guvenlik"] = verdict["karar"]  # #406: the gate only labels; the text stays, marked, as data
        if best:
            out.update(ok=True, yol=best_path, katman=LAYER[best_path or "sayfa"], metin=best, kisa=len(best) < need)
        else:  # the site itself shut the door (login wall, 401/403, CAPTCHA): the person's own session reads it
            wall = [k for p, k, _ in trail if k in OUT_OF_REACH and LAYER.get(p) not in ("K4", "K5")]
            out["kuyruk"] = bool(wall) and session.enqueue(url, wall[0].lower(), what, lang)
        if self.tdm_seen:
            with self._lock:
                self.card["siteler"].setdefault(host, {"yollar": {}})["tdm"] = True  # information only (#414)
        out["tdm"] = self.tdm_seen
        self.save()
        tried = ", ".join(f"{p} ({k})" for p, k, _ in trail)
        wait = f" {DOT} waiting: your own session: {url}" if out["kuyruk"] else ""
        out["not"] = f"tried: {tried}" + wait
        out["iz"], out["sure_sn"] = trail, round(self.clock() - start, 2)
        return out


_PAGE: dict[Any, Router] = {}  # one router per transport for the pages a scan reads for itself
_CACHE: dict[tuple[Any, str], tuple[float, dict[str, str], bytes]] = {}
_ROBOTS: dict[tuple[Any, str], tuple[float, tuple[bool, float], list[str]]] = {}
_CACHE_LOCK = threading.Lock()
_STATE = threading.Lock()
_LOCKS: dict[str, threading.Lock] = {}


def _host_lock(host: str) -> threading.Lock:
    with _STATE:
        return _LOCKS.setdefault(host, threading.Lock())


def page(url: str, fetch: Callable[[str], bytes] = paths.fetch) -> bytes:
    """One page a scan reads for itself (a finding's own page, a sitemap) under the router's rules: never LinkedIn,
    never a private address. A refusal raises paths.Blocked as before."""
    if _under(host_of(url), NEVER):
        raise ValueError("LinkedIn is never read")
    paths.check_url(url, resolve=False)
    with _CACHE_LOCK:
        rt = _PAGE.get(fetch) or _PAGE.setdefault(fetch, Router(fetch=fetch))
    rt.robots_for(url)
    return rt.fetch(url)[1]


def _fetch_get(fetch: Callable[[str], bytes]) -> Get:
    def get(url: str, headers: dict[str, str], data: bytes | None) -> tuple[int, dict[str, str], bytes]:
        if data is not None:
            raise Fail("KAPALI", "no POST through a plain fetch")
        return 200, {}, fetch(url)

    return get


def _no_tools(cmd: list[str], stdin: bytes | None, timeout: float) -> str:
    raise Fail("ARAC_YOK", "offline web: no tools")


def _no_sleep(s: float) -> None:
    return None


def _ig_code(url: str) -> str:
    m = re.search(r"/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)", url)
    if not m:
        raise Fail("YOK", "not a single post link (profiles are never read)")
    return m.group(1)


def _charset(ctype: str) -> str:
    m = re.search(r"charset=([\w-]+)", ctype or "", re.I)
    try:
        return codecs.lookup(m.group(1)).name if m else "utf-8"
    except LookupError:
        return "utf-8"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a: Any, **k: Any) -> None:
        return None  # the SearXNG address the person gave answers itself; it never sends us elsewhere


def _searx_get(url: str, headers: dict[str, str], data: bytes | None) -> tuple[int, dict[str, str], bytes]:
    """The one place a local address is allowed: the SearXNG the person set up (often 127.0.0.1)."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": paths.UA, "Accept": "application/json"})  # noqa: S310
    with opener.open(req, timeout=20) as r:
        return r.status, {}, r.read(paths.MAX_BYTES)


def _public_result(url: str) -> bool:
    try:
        paths.check_url(url, resolve=False)
    except paths.PrivateAddress:
        return False
    return not _under(host_of(url), NEVER)


def search(query: str, get: Get = _searx_get) -> list[dict[str, str]]:
    """SearXNG search, only when the person gave an address. Results are masked and gate-checked; a result that
    points at a private or local address, or at LinkedIn, is dropped."""
    base = settings()["searxng"]
    if not base:
        return []
    _, _, body = get(f"{base}/search?" + urllib.parse.urlencode({"q": query, "format": "json"}), {}, None)
    rows = []
    for r in json.loads(body).get("results", [])[:20]:
        url, text = str(r.get("url", "")), mask(f"{r.get('title', '')} {r.get('content', '')}")
        if _public_result(url):  # #406: labelled, never dropped
            rows.append(
                {
                    "url": url,
                    "baslik": mask(str(r.get("title", ""))),
                    "metin": text,
                    "guvenlik": gate.check(text)["karar"],
                }
            )
    return rows


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    r = Router().read(sys.argv[1])
    print(json.dumps({k: v for k, v in r.items() if k != "metin"}, ensure_ascii=False))
    print(r["metin"][:800])
