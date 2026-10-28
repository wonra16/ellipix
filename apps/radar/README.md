# Ellipix Radar (local)

The product Radar: the owner's nightly radar, productised. Every person scans with their own profile, on their own
computer; the cloud night scan (WS-5, `sunucu/`) writes the same output files.

- `scan.py` night / "run now" scan · `quick.py` "research this now" (a topic or links) · `agenda.py` agenda strip
- `collect.py` collectors (open APIs and RSS only) · `gate.py` safety gate (rule tier) · `scale.py` score scale
- `provenance.py` first source, near-copy clusters, pioneer loop · `topics.py` followed topics and source states
- `cost.py` monthly credit estimate · `brain.py` optional local model (the person's Ollama) · `desk_mount.py` desk routes
- `seed/sources.json` starter source pack (incl. CN/JP/KR/TR pioneer feeds) · `rules.json` word lists · `messages.json`
- `extension/` the browser extension (MV3, load unpacked): one "Save to Radar" button on X, YouTube and GitHub

Rules: code and data never mix (`RADAR_KOK` must point outside this folder); a refusal (401/403/429/challenge) is
written as "could not look" and the host is not asked again that run; X is never fetched by the scan (only saved by
the person in their own session); Reddit is a signal and off by default; no model call costs money.

```sh
RADAR_KOK=<data>/radar python -I apps/radar/scan.py           # nightly
RADAR_KOK=<data>/radar python -I apps/radar/scan.py --elle    # run now (keeps the nightly report)
```

Tests: `tests/radar/`.

## Own-session reading (driver contract)

A refused page (403/429/login wall/challenge) goes to `durum/oturum-kuyrugu.json` and the person gets one approval
card per site in Today (`veri/onaylar_v2.json`, `radar_oturum: <host>`). Nothing is read before a yes.
A driver is the person's own agent in their own signed-in browser (today Claude in Chrome or our extension; any
agent browser can be plugged in). It uses the extension key (`Authorization: Bearer <key>`):

- `POST /api/v2/radar/oturum/is` -> `{isler: [{id, url, host, kural: "salt_okuma"}]}`: only approved sites, one page
  per site at a time, at least 20 s apart, at most 30 a day.
- `POST /api/v2/radar/oturum/sonuc` `{id, durum: okundu|captcha|giris_yok|yok, linkler[], sayim{}}`: only link,
  counts and outbound links are kept. `captcha` / `giris_yok` pause the site for the day and hand it back.

The driver never types a password, never posts, likes, follows or messages, never solves a CAPTCHA, never hides
who it is. LinkedIn and machine endpoints (APIs, feeds, archives) never enter the queue.

First driver (#385): **Playwright MCP in extension mode** (`npx @playwright/mcp@<pinned> --extension`, Apache-2.0).
It attaches to the person's own open Chrome through the Playwright extension, so it reads with their own sign-ins
and no copy of anything leaves the browser. The person's agent asks `oturum/is`, opens each page with Playwright MCP,
and answers `oturum/sonuc`, under the rules above.

## Access network (`erisim.py`, ledger #318 #319 #361 #385 #410 #414)

`erisim.Router().read(url)` picks a path per URL, cheapest first, and returns clean text or queues the page:

| Layer | Paths |
|---|---|
| K1 official / free | Reddit post RSS, YouTube and TikTok oEmbed, Instagram embed caption, GitHub API (description + README) |
| K2 local fetchers | `sayfa` (trafilatura), `belge` (MarkItDown: PDF, Word, slides), `ytdlp` (metadata), `instaloader` (one post) |
| K2b headless | `crawl4ai` (pages that need JavaScript; rendered HTML -> trafilatura) |
| K3 own session | `oturum_kopyasi` (off by default, below); otherwise the own-session queue above |
| K4 archive | Wayback Machine (raw copy), archive.ph newest |
| K5 paid | Apify, only with the person's own key (`RADAR_APIFY_ANAHTAR`, sent as a header) |

Where it runs: "research this now" links (`quick.link_result`), and the page a scan reads for a finding's date and
sitemap (`provenance` via `erisim.page`); the nightly scan, the trail and source reading fetch only machine
endpoints and feeds, all through `paths.fetch`, which carries the SSRF guard below.

A path that answers with too little text (an oEmbed title) is kept while the next is tried; if nothing longer comes,
the short text is the read, marked `kisa`. The own-session queue is only for pages the site itself shuts (login
wall, 401/403, CAPTCHA, rate limit after one retry); an empty page or refusing archives do not queue it. Scorecard and cost
counter: `durum/erisim-karnesi.json` (per host and path: ok, failures, streak, last error, seconds; requests per
layer, Apify pages and estimated dollars). Three hard failures in a row send a path to the end of that host's chain
for 7 days. Tools run as separate processes: `RADAR_ARAC_PY` (or `RADAR_PY_TRAFILATURA`, `RADAR_PY_YT_DLP`,
`RADAR_PY_INSTALOADER`, `RADAR_PY_MARKITDOWN`, `RADAR_PY_CRAWL4AI`); versions are pinned in the `erisim` group.

Built in, not settings: human pace per host (2 s floor, slower for social sites, Crawl-delay honoured, daily caps);
e-mails, phone numbers, @handles, Reddit user names and author fields masked; LinkedIn never; X only in the
person's own session; every text passes `gate.check` and a blocked text is not kept.
Robots and TDM (#414, replaces the #324 stop): an AI-bot ban in robots.txt, `/.well-known/tdmrep.json`,
`tdm-reservation: 1` or `noai` do not stop a read and do not queue the page; the reservation is written on the
scorecard as information (`siteler.<host>.tdm`, and `tdm` in the result). Crawl-delay is still honoured as pace.
SSRF guard (`paths.check_url`, `paths.OPENER`): http(s) only; loopback, private, link-local, CGNAT, multicast and
metadata addresses refused, on the address DNS gives at connect time and on every redirect hop; no proxies from
the environment; tools get the address checked before they run, Crawl4AI checks every request the browser makes;
tools never inherit key or token variables. No listening on the network: the headless browser runs over
Playwright's pipe (dedicated mode, no debugging port) with QUIC, media-router discovery and WebRTC UDP turned off
(`erisim.NO_LISTEN`), so Windows never shows a firewall prompt; live check `olcum/dinleme.py`, doctor line
`listen_loopback` for the desk and MCP servers. Not used: gallery-dl (GPL), AGPL tools (#385), stealth or proxy services.

**Session copy** (#410, Settings > Scans and agents > "Pages that need a sign-in", one switch, off by default): a
local process reads the page with the person's own browser session on this computer: yt-dlp
`--cookies-from-browser <browser>` for YouTube, TikTok, Instagram, X and Reddit, or the person's Agent Reach command
(`agent_reach` in `durum/erisim-ayar.json`: an allowlist, `agent-reach` or `agent-reach.exe` followed only by
read words such as `read`, `get`, `fetch`, `--json`, and `{url}` exactly once; anything else is refused).
We never read, store or return the cookie (only whitelisted fields come back), it is refused in the cloud
(`RADAR_BULUT=1`), it reads only, at the own-session pace (`session.limits`), with the same masking and gate.

SearXNG: `erisim.search(q)` only when the person gave an address (`searxng`, the one local address allowed, no
redirects); results pointing at a private address or LinkedIn are dropped.

Crawl4AI (Apache-2.0) is in the `erisim` group, pinned. Notice: "This product includes software developed by
UncleCode (https://x.com/unclecode) as part of the Crawl4AI project (https://github.com/unclecode/crawl4ai)."
Its MCP server is part of the Crawl4AI Docker server (`/mcp/sse`), not a pip package; it is not bundled, and the
router calls the library directly. Crawl4AI pulls stealth helpers as dependencies; we never turn them on (honest
user agent, no fingerprint masking).
