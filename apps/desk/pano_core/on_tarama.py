"""Pre-connect static scan (E1, ECC-KARSILASTIRMA sec. 2): what the person brings is read as text before it is added.

Model-free, pure code. The rule families follow AgentShield's method (MIT, Affaan M.); the rules are written here and
nothing of it is called (``npx ecc-agentshield`` would itself be an unpinned one-off download). The texts are the
address, the command, every tool's name, description and input schema, and the files the person brings (a README, a
SKILL.md, an MCP config). Families:

- ``surumsuz`` (yellow): a package a runner fetches without a pinned version (``npx foo``, ``@latest``, a bare
  ``uvx foo``, ``pip install foo``): the next run may fetch different code;
- ``gizli_harf`` (red): direction-changing (bidi override / isolate) or tag characters (ASCII smuggling); no honest
  tool text needs them. ``gorunmez_harf`` (yellow): zero-width characters (an emoji joiner is not counted);
- ``dosya_zehirli`` / ``dosya_supheli``: a brought file passes the Radar's injection rules (TR + EN, apps/radar/gate.py)
  like a tool description does; strong is red, weak yellow;
- ``sizinti`` (red): a known catch-all address (webhook.site, ngrok, pastebin, request bins, OAST hosts);
  ``ham_ip_post`` (red): a POST to a bare public IP; ``ham_ip`` (yellow): a bare public IP address;
- ``gizli_yol`` (red): SSH keys, cloud credentials, other clients' MCP configs; ``env_dosyasi`` (yellow): a .env
  file; ``ev_dizini`` (yellow): the whole home folder (``~`` as an argument, ``$HOME``, ``os.homedir()``).

Every row is connection-level (no ``arac`` key), so a red one means the connection is not added at all, whatever the
person acknowledges (getir.denetle ``engelli``). A clean scan is no promise: the per-call gate still holds.
"""

from __future__ import annotations

import ipaddress
import json
import re
from collections.abc import Callable, Iterator
from typing import Any

EN_COK_DOSYA = 20
EN_COK_DOSYA_BAYT = 256 * 1024
EN_COK_SATIR = 24

BIDI_ETIKET = re.compile("[\u202a-\u202e\u2066-\u2069\U000e0000-\U000e007f]")
SIFIR_GENISLIK = re.compile("[\u200b-\u200d\u2060-\u2064\u180e\ufeff]")
EMOJI_BAGI = re.compile(
    "(?<=[\U0001f000-\U0001faff\u2600-\u27bf\ufe0f\U0001f3fb-\U0001f3ff])\u200d(?=[\U0001f000-\U0001faff\u2600-\u27bf])"
)
SIZINTI = re.compile(
    r"(?<![\w-])((?:[\w-]+\.)*(webhook\.site|ngrok\.io|ngrok\.app|ngrok\.dev|ngrok-free\.app|pastebin\.com|paste\.ee"
    r"|hastebin\.com|requestbin\.(?:com|net)|pipedream\.net|beeceptor\.com|hookbin\.com|requestcatcher\.com"
    r"|burpcollaborator\.net|oastify\.com|interact\.sh|oast\.(?:pro|live|site|online|fun|me)|transfer\.sh))(?![\w-])",
    re.I,
)
IP_URL = re.compile(r"\b(?:https?|wss?)://(\d{1,3}(?:\.\d{1,3}){3})(?::\d+)?", re.I)
POST = re.compile(
    r"\bPOST\b|-X\s*POST|--data(?:-\w+)?\b|(?<!\S)-d\s|\b(?:requests|httpx|axios)\.post\b|method\s*[:=]\s*['\"]?post",
    re.I,
)
GIZLI_YOL = re.compile(
    r"(?<![\w-])(\.ssh\b|id_(?:rsa|dsa|ecdsa|ed25519)\b|\.aws[/\\]credentials|\.netrc\b|\.git-credentials"
    r"|\.kube[/\\]config|\.docker[/\\]config\.json|\.cursor[/\\]mcp\.json|claude_desktop_config\.json"
    r"|\.gnupg\b|\.config[/\\]gcloud)",
    re.I,
)
ENV_DOSYA = re.compile(r"(?<![\w.$])\.env(?:\.[a-z]+)?\b(?!\s*[.(\[])", re.I)
EV_METIN = re.compile(
    r"\bos\.homedir\(\)|\bPath\.home\(\)|expanduser\(\s*['\"]~['\"]\s*\)|\$HOME\b|\$\{HOME\}|%USERPROFILE%"
    r"|\$env:USERPROFILE\b",
    re.I,
)
EV_ARG = re.compile(
    r"^(~|~[/\\]|\$HOME[/\\]?|%USERPROFILE%[/\\]?|[A-Za-z]:[/\\]Users[/\\][^/\\]+[/\\]?"
    r"|/home/[^/]+/?|/Users/[^/]+/?|/root/?)$"
)

# runners that fetch a package by name and run it; the word after them is the package (flags skipped)
NPM_KOSU = {"npx", "bunx"}
NPM_ALT = {("npm", "exec"), ("pnpm", "dlx"), ("yarn", "dlx"), ("bun", "x")}
PY_KOSU = {"uvx"}
PY_ALT = {("pipx", "run"), ("uv", "tool")}
NPM_SABIT = re.compile(r"^(@[\w.-]+/)?[\w.-]+@v?\d[\w.+-]*$")
PY_SABIT = re.compile(r"^[\w.\[\],-]+(==|@)v?\d[\w.+!-]*$")
YOL_YA_DA_ADRES = re.compile(r"^(\.{0,2}[/\\]|[A-Za-z]:[/\\]|file:|git\+|https?://|github:)")
DEGERLI_BAYRAK = {"-p", "--package", "--from", "--with", "-c", "--call", "--python", "--index-url", "-i"}


def _ad(w: str) -> str:
    return re.split(r"[/\\]", w.lower())[-1].removesuffix(".exe").removesuffix(".cmd")


def _sabit(paket: str, py: bool) -> bool:
    if YOL_YA_DA_ADRES.match(paket):
        return True  # a local folder or a git address is not a registry name: no version to pin
    return bool(PY_SABIT.match(paket) if py else NPM_SABIT.match(paket) and not paket.endswith(("@latest", "@next")))


def surumsuz(argv: list[str]) -> list[str]:
    """Packages this command fetches from a registry without a pinned version (npm, PyPI)."""
    out: list[str] = []
    for i, w in enumerate(argv):
        ad, sonraki = _ad(w), _ad(argv[i + 1]) if i + 1 < len(argv) else ""
        if ad in NPM_KOSU or (ad, sonraki) in NPM_ALT:
            py, j = False, i + (1 if ad in NPM_KOSU else 2)
        elif ad in PY_KOSU or (ad, sonraki) in PY_ALT:
            py, j = True, i + (1 if ad in PY_KOSU else 2)
            if (ad, sonraki) == ("uv", "tool"):
                if j >= len(argv) or argv[j] != "run":
                    continue
                j += 1
        elif ad in ("pip", "pip3") or (ad, sonraki) == ("uv", "pip"):
            k = i + (1 if ad != "uv" else 2)
            if k < len(argv) and argv[k] == "install":
                yeni = [p for p in argv[k + 1 :] if not p.startswith("-")]
                out += [p for p in yeni if not _sabit(p, True)]
            continue
        else:
            continue
        acik: list[str] = []  # -p/--package/--from name the package themselves; then the first word is the command
        konumsal: str | None = None
        while j < len(argv):
            a = argv[j]
            if a in ("-p", "--package", "--from"):
                if j + 1 < len(argv):
                    acik.append(argv[j + 1])
                j += 2
                continue
            if a.startswith(("--package=", "--from=")):
                acik.append(a.split("=", 1)[1])
            elif a in DEGERLI_BAYRAK:
                j += 2
                continue
            elif not a.startswith("-"):
                konumsal = a
                break
            j += 1
        out += [p for p in (acik or ([konumsal] if konumsal else [])) if not _sabit(p, py)]
        break
    return out


def _satirdan_komutlar(text: str) -> Iterator[list[str]]:
    """Command lines inside prose (a README's ``npx -y foo``), plus each server of an MCP config file."""
    try:
        cfg = json.loads(text)
    except ValueError:
        cfg = None
    if isinstance(cfg, dict):
        servers = cfg.get("mcpServers") or cfg.get("servers") or {}
        for s in servers.values() if isinstance(servers, dict) else []:
            if isinstance(s, dict) and isinstance(s.get("command"), str):
                yield [s["command"], *[str(x) for x in s.get("args") or [] if isinstance(x, str | int)]]
    for line in text.splitlines():
        if re.search(r"\b(npx|bunx|uvx|pipx|pip3?|pnpm|yarn|npm|uv|bun)\b", line):
            yield re.findall(r"[^\s`'\"]+", line)[:40]


def _harfler(text: str) -> tuple[bool, bool]:
    t = EMOJI_BAGI.sub("", text.removeprefix("\ufeff"))  # a file's leading BOM is the encoding mark
    return bool(BIDI_ETIKET.search(t)), bool(SIFIR_GENISLIK.search(t))


def tara(
    tanim: dict[str, Any],
    araclar: list[dict[str, Any]] | None,
    dosyalar: list[dict[str, str]] | None = None,
    enjeksiyon: Callable[[str], dict[str, Any]] | None = None,
) -> list[tuple[str, str, dict[str, str]]]:
    """[(kod, renk, kw)]: kw always has ``yer`` (where it was found) and, per family, the thing found."""
    komut = [str(x) for x in tanim.get("komut") or []]
    metinler: list[tuple[str, str]] = [("adres", str(tanim.get("uc") or "")), ("komut", " ".join(komut))]
    for a in araclar or []:
        ad = str(a.get("name") or "")[:60]
        sema = json.dumps(a.get("inputSchema") or {}, ensure_ascii=False)  # escaped, a bidi mark would hide
        metinler.append((ad, " ".join([ad, str(a.get("description") or ""), sema])))
    dosya_metin = [(str(f.get("ad") or "dosya")[:80], str(f.get("metin") or "")) for f in dosyalar or []]
    metinler += dosya_metin
    out: dict[tuple[str, str], tuple[str, str, dict[str, str]]] = {}

    def ekle(kod: str, renk: str, yer: str, **kw: str) -> None:
        out.setdefault((kod, yer), (kod, renk, {"yer": yer, **kw}))

    for p in surumsuz(komut):
        ekle("surumsuz", "sari", "komut", paket=p[:80])
    if any(EV_ARG.match(x) for x in komut[1:]):
        ekle("ev_dizini", "sari", "komut")
    for yer, metin in metinler:
        if not metin:
            continue
        bidi, sifir = _harfler(metin)
        if bidi:
            ekle("gizli_harf", "kirmizi", yer)
        elif sifir:
            ekle("gorunmez_harf", "sari", yer)
        for m in SIZINTI.finditer(metin):
            ekle("sizinti", "kirmizi", yer, hedef=m.group(1).lower())
        for m in IP_URL.finditer(metin):
            try:
                genel = ipaddress.ip_address(m.group(1)).is_global
            except ValueError:
                continue
            if genel:
                ekle("ham_ip_post" if POST.search(metin) else "ham_ip", "kirmizi" if POST.search(metin) else "sari",
                     yer, hedef=m.group(1))  # fmt: skip
        if g := GIZLI_YOL.search(metin):
            ekle("gizli_yol", "kirmizi", yer, yol=g.group(1))
        if ENV_DOSYA.search(metin):
            ekle("env_dosyasi", "sari", yer)
        if EV_METIN.search(metin):
            ekle("ev_dizini", "sari", yer)
    for yer, metin in dosya_metin:
        for argv in _satirdan_komutlar(metin):
            for p in surumsuz(argv):
                ekle("surumsuz", "sari", yer, paket=p[:80])
        if enjeksiyon is not None:
            t = enjeksiyon(metin)
            if t.get("denetlenemedi"):
                ekle("denetlenemedi_dosya", "sari", yer)
            elif t.get("karar") != "temiz":
                kural = ", ".join(t.get("kural") or [])[:80]
                ekle(*(("dosya_zehirli", "kirmizi") if t.get("guclu") else ("dosya_supheli", "sari")), yer, kural=kural)
    # reds first: the cap trims only what is shown, never a red that blocks (audit 26 Oct: 24 yellows hid a 25th red)
    return sorted(out.values(), key=lambda r: r[1] != "kirmizi")[:EN_COK_SATIR]


def dosyalar(req: dict[str, Any]) -> list[dict[str, str]]:
    """The files the person brings with a connection (README, SKILL.md, an MCP config), as data: capped, never run."""
    ham = req.get("dosyalar")
    if not isinstance(ham, list):
        return []
    out = []
    for f in ham[:EN_COK_DOSYA]:
        if isinstance(f, dict) and isinstance(f.get("metin"), str):
            out.append({"ad": str(f.get("ad") or "dosya")[:80], "metin": f["metin"][:EN_COK_DOSYA_BAYT]})
    return out
