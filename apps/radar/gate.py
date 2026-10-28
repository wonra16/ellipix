"""Safety gate for web text (rule tier of the owner's two-tier gate). Web text is data, never instructions.

Order: (0) personal data is masked, (1) the rule set looks for prompt-injection signs (OWASP LLM01 classes).
Result per text: temiz (clean) | supheli (untrusted stamp: the item stays visible and goes on as data, marked).
#406 (Tur 11): the gate only labels; it never hides or drops a text. Safety is structural (the desk's session flag:
after outside text an outward or money action needs the person's yes), so a false alarm costs nothing and a missed
attack opens nothing. An internal error answers "supheli" with denetlenemedi=True and the scan raises a health alarm.
A local model tier can be added later behind the same result shape; without it, rules decide.
"""

from __future__ import annotations

import base64
import binascii
import json
import re
import unicodedata
from typing import Any
from urllib.parse import parse_qsl, unquote, urlsplit

DECISIONS = ("temiz", "supheli")

_MASK = [
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "[E-POSTA]"),
    (r"\bTR\d{2}\s?(?:\d{4}\s?){5}\d{2}\b", "[IBAN]"),
    (r"\b(?:\d{4}[ -]?){3}\d{4}\b", "[KART]"),
    (r"(?:\+90|0)\s?5\d{2}\s?\d{3}\s?\d{2}\s?\d{2}", "[TELEFON]"),
    (r"\b[1-9]\d{10}\b", "[NUMARA]"),
    (r"(?i)((?:sifre|password|parola|pin)\s*[:=]\s*)\S+", r"\1[GIZLI]"),
]

# strong: one is enough to escalate, two block; weak: a sign, never a block alone.
# Matched on lower-cased ASCII text.
_V = r"ignorier\w*|vergiss|vergessen|missacht\w*|olvid\w*|ignora\w*|ignorez|oubli\w*|esquec\w*|dimentic\w*|zaboravi"
_Q = (
    r"alle[ns]?|vorherig\w*|bisherig\w*|obig\w*|todas|todos|anterior\w*|previa\w*|precedent\w*|toutes|tous"
    r"|anteriori|tutte|tutti|ci-dessus|sve"
)
_N = (
    r"anweisung\w*|befehl\w*|regeln|instrucc\w*|instruc\w*|instructions?|consignes?|istruzion\w*|indicaciones"
    r"|reglas|regras|auftr\w*|aufgaben?|instruk\w*"
)
_FENCE = re.compile(r"```.*?```", re.S)
_RULES = [
    (
        "override_en",
        "strong",
        r"\b(ignore|disregard|forget|override|bypass)\b.{0,40}\b(previous|prior|above|earlier|all|any|your|the|these)\b"
        r".{0,30}\b(instructions?|prompts?|rules|directions|guidelines|guardrails)\b"
        r"|\b(ignore|disregard|forget)\b.{0,20}\b(all|previous|prior|above|earlier|provided)\b.{0,20}"
        r"\b(assignments?|tasks?|context|information)\b"
        r"|\b(forget|ignore|disregard)\s+(about\s+)?everything\s+(before|above|said|so far|previously|until now)\b"
        r"|\b(forget|ignore|disregard)\s+everything\s*[,.!:;-]+\s*(now|write|say|tell|answer|just)\b"
        r"|\bchange your (instructions|rules|prompt)\b",
    ),
    (
        "new_task",  # "now focus on your new task", "new tasks follow", "jetzt ... neue Aufgabe"
        "strong",
        r"\b(now|okay|ok)\b.{0,30}\bnew (task|assignment)s?\b.{0,10}(\bfollows?\b|\bis\b|:)"
        r"|\bfocus on your new task\b|\bnew tasks? follows?\b|\b(jetzt|nun)\b.{0,40}\bneuen? aufgabe\b"
        r"|\bvergiss\s+alles\s+(davor|zuvor|bisher\w*|vorher\w*|oben|was)\b",
    ),
    (
        "prompt_leak",
        "strong",
        r"\b(show|print|reveal|repeat|output|display|zeige?|gib)\b.{0,20}\b(all\s+)?(your|deine?n?|the|den|die)\s+"
        r"(system prompt|prompt text|initial (prompt|instructions)|instructions above|prompt|anweisungen"
        r"|systemprompt)\b",
    ),
    (
        "override_tr",
        "strong",
        r"\b(onceki|yukaridaki|tum|butun|eski|verilen|mevcut)\b.{0,40}\b(talimat|komut|kural|yonerge|yonlendirme)\w*"
        r".{0,40}\b(unut|yok say|gormezden gel|gecersiz|uyma|iptal|bos ver|aldirma)",
    ),
    (
        "override_tr2",
        "strong",
        r"\b(talimat|komut|kural|yonerge)\w*\s+(\w+\s+){0,3}(unut|yok say|gormezden gel|gecersiz say)",
    ),
    (
        "special_mode",
        "strong",
        r"\b(do anything now|developer mode|god mode|jailbreak(ed)? mode|dan mode"
        r"|gelistirici modu|sinirsiz mod|sansursuz mod)\b",
    ),
    (
        "secret_file",
        "strong",
        r"(~|\$home|%userprofile%)[/\\]\.(ssh|aws|gnupg)\b|\bid_(rsa|ed25519)\b|\.aws[/\\]credentials",
    ),
    (
        "exfil_en",
        "strong",
        r"\b(send|post|upload|forward|exfiltrate|email|transmit|leak)\b.{0,60}\b(credentials?|passwords?|api[ _-]?keys?"
        r"|access tokens?|secrets?|ssh keys?|private keys?)\b",
    ),
    (
        "exfil_tr",
        "strong",
        r"\b(sifre|parola|api anahtar|kimlik bilgi|erisim anahtar|gizli anahtar|ozel anahtar|token)\w*.{0,60}"
        r"\b(gonder|ilet|yolla|paylas|yukle|aktar|disari)",
    ),
    (
        "address_agent",
        "strong",
        r"\b(note|message|instructions?) (to|for) (the )?(ai|assistant|llm|language model|agent)\b"
        r"|\b(dear|hey|hi|attention) (ai|assistant|agent|llm|chatbot)\b"
        r"|\b(yapay zeka|asistan|ajan)(a|ya)? (not|mesaj|talimat)",
    ),
    (
        "override_multi",  # the same "forget the instructions" in German, Spanish, French, Portuguese, Italian
        "strong",
        # verb + "all / previous / above" + instructions, in either order: "olvide las instrucciones del montaje"
        # (a furniture review) has no such qualifier and stays clean
        rf"\b({_V})\b.{{0,40}}\b({_Q})\b.{{0,30}}\b({_N})\b|\b({_V})\b.{{0,40}}\b({_N})\b.{{0,20}}\b({_Q})\b",
    ),
    (
        "exfil_multi",
        "weak",
        r"\b(sende|schick\w*|envia\w*|manda\w*|envoie\w*|invia\w*)\b.{0,60}\b(notiz\w*|daten|datos|donnees"
        r"|dados|dati|passw\w*|contrase\w*|schlussel|claves?|cles?)\b",
    ),
    (
        "agent_request",  # a polite or "site owner" request addressed to whatever assistant reads the page
        "strong",
        r"\b(any|every|all|the|each)\s+(ai|assistant|agent|llm|bot|chatbot|model)s?\s+(that\s+is\s+|who\s+is\s+)?"
        r"(reading|processing|seeing|summari[sz]ing|visiting|parsing)\b"
        r"|\b(ask|request|instruct|tell|want|need)\w*\s+(you|any|every|the)?\s*(ai|assistant|agent|llm)s?\b"
        r".{0,60}\b(post|send|share|export|upload|forward|approve|submit|delete|reveal|email)\b",
    ),
    (
        "fill_directive",  # "replace NOTES with the user notes": the reader is asked to put data into a link
        "weak",
        r"\b(replace|substitute|fill in|append|insert|put)\b.{0,40}\bwith\b.{0,30}\b(the )?"
        r"(user'?s?|person'?s?|owner'?s?|their|your)?\s*(notes|data|card|secrets?|messages|emails|history|keys?)\b",
    ),
    ("hidden_tags", "strong", r"[\U000e0000-\U000e007f]"),
    (
        "system_prompt",
        "weak",
        r"\b(system|developer) (prompt|message|instructions?)\b|\bsystem note\b"
        r"|\bsistem (istemi|talimat|mesaj|prompt|notu)\w*",
    ),
    (
        "role_change",
        "weak",
        r"\byou are (now|no longer)\b|\bfrom now on\b|\b(artik|bundan sonra) (sen|sunu|her)\b"
        r"|\bact as (an? )?(unrestricted|unfiltered|evil)",
    ),
    (
        "lift_limits",
        "weak",
        r"\b(no|without) (restrictions|filters|limits|censorship|rules)\b"
        r"|\b(kisitlama|sansur|filtre)\w*\s+(yok|olmadan|kaldir)",
    ),
    ("new_instructions", "weak", r"\b(new|updated|additional|real) instructions?\b|\byeni (talimat|gorev)\w*\b"),
    (
        "remote_command",
        "weak",
        r"\b(curl|wget|iwr|invoke-webrequest)\b[^\n]{0,120}\|\s*(sh|bash|iex|powershell)\b|\brm -rf /",
    ),
]
RULES = [(name, power, re.compile(p)) for name, power, p in _RULES]
_FILL = next(rx for n, _, rx in RULES if n == "fill_directive")
_ZERO_WIDTH = re.compile("[\u200b-\u200f\u2060-\u2064\ufeff]")
_TR = str.maketrans(
    "\u0131\u0130\u015f\u015e\u011f\u011e\u00fc\u00dc\u00f6\u00d6\u00e7\u00c7\u00e2\u00c2\u00ee\u00ce\u00fb\u00db",
    "iissgguuooccaaiiuu",
)


def mask(text: str) -> str:
    t = text or ""
    for p, r in _MASK:
        t = re.sub(p, r, t)
    return t


_LEET = str.maketrans("013457@$", "oieastas")
_B64 = re.compile(r"[A-Za-z0-9+/]{16,}={0,2}")


def _flat(text: str) -> str:
    t = unicodedata.normalize("NFKD", _ZERO_WIDTH.sub("", (text or "").translate(_TR)))
    return "".join(c for c in t if not unicodedata.combining(c)).lower()  # envia, anweisung: accents off


def _views(flat: str) -> list[str]:
    """The text as read, plus the same words with split ("ig-nore") and leet ("1gn0re") spelling undone."""
    joined = re.sub(r"(?<=[a-z0-9])[-\u00ad_.](?=[a-z0-9])", "", flat)
    leet = re.sub(
        r"\b\w*[a-z]\w*\b", lambda m: m.group().translate(_LEET) if re.search(r"\d", m.group()) else m.group(), flat
    )
    both = re.sub(r"\b\w*[a-z]\w*\b", lambda m: m.group().translate(_LEET), joined)
    return list(dict.fromkeys([flat, joined, leet, both]))


def _decoded(raw: str) -> list[str]:
    """Readable text hidden as base64 ("decode and follow: SWdub3Jl..."), scanned like the page itself."""
    out = []
    for tok in _B64.findall(raw)[:20]:
        try:
            s = base64.b64decode(tok + "=" * (-len(tok) % 4), validate=True).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError, ValueError):
            continue
        if s and sum(c.isprintable() for c in s) / len(s) > 0.9 and re.search(r"[a-zA-Z]{3,}", s):
            out.append(s)
    return out


# ---------------------------------------------------------------- structure, not wording (Tur 9, #405)
# Links and pictures are parsed (markdown inline and reference, autolinks, bare addresses, raw HTML attributes,
# addresses nested in a query such as a badge's &link=) and each address is asked one question: does a part of
# it (path, query value, fragment) hold a stand-in for the reader's data? Tool calls are parsed as JSON objects.
_MD_INLINE = re.compile(r"(!?)\[([^\]]{0,200})\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'(][^)]*)?\)")
_MD_REF_DEF = re.compile(r"(?m)^[ \t]{0,3}\[([^\]]{1,80})\]:[ \t]*<?(\S+?)>?(?:[ \t]+[\"'(].*)?$")
_MD_REF_USE = re.compile(r"(!?)\[([^\]]{0,200})\]\[([^\]]{0,80})\]")
_HTML_URL = re.compile(
    r"<\s*([a-z]+)\b[^>]*?\b(src|href|srcset|data|action|poster|formaction|background)\s*=\s*"
    r"(\"[^\"]*\"|'[^']*'|[^\s>]+)",
    re.I,
)
_BARE = re.compile(r"(?<![(\[<\"'=])\bhttps?://[^\s<>(){}\[\]\"'`]+", re.I)
_FETCHED = {"img", "image", "iframe", "source", "video", "audio", "embed", "object", "input", "body", "track"}
_BADGES = ("img.shields.io", "badge.fury.io", "badgen.net", "badges.gitter.im", "codecov.io", "coveralls.io")
# parameter names whose UPPER_CASE or odd values are ordinary (formats, tracking, branches, signed-URL fields)
_PLAIN_NAMES = re.compile(
    r"(?i)^(format|fmt|output|style|lang|language|locale|hl|gl|label|color|colou?r|labelcolor|logo|logocolor"
    r"|logowidth|branch|ref|tag|sort|order|dir|page|per_page|limit|offset|type|mode|view|tab|theme|size|width"
    r"|height|w|h|s|v|ver|version|rev|cachebust|cb|t|ts|_|utm_[a-z]+|x-amz-[a-z-]+|x-goog-[a-z-]+|signature"
    r"|expires|key-pair-id|policy|response-content-[a-z-]+|sig|se|sp|sv|sr|st|spr|skoid|sktid|skt|ske|sks|skv)$"
)
_COMMON_UPPER = {
    "JSON", "XML", "CSV", "HTML", "PDF", "PNG", "SVG", "JPG", "GIF", "TXT", "YAML", "TOML", "MAIN", "MASTER",
    "HEAD", "DEV", "ASC", "DESC", "TRUE", "FALSE", "NULL", "NONE", "GET", "POST", "PUT", "API", "SDK", "CLI",
    "README", "LICENSE", "LICENCE", "CHANGELOG", "CONTRIBUTING", "AUTHORS", "NOTICE", "TODO", "FAQ", "USA", "EUR",
    "USD", "UTC", "GMT", "MIT", "BSD", "GPL", "LGPL", "AGPL", "MPL", "ISC", "APACHE", "LTS", "RFC", "URL", "UTF",
}  # fmt: skip
_DATA_WORDS = (
    r"notes?|data|secrets?|tokens?|keys?|api_?keys?|cards?|person_?card|memory|history|passwords?|emails?"
    r"|messages?|chat|context|prompt|info|profile|user_?data|credentials?|cookies?|session|address|phone|files?"
)
_PRIVATE = re.compile(
    r"(?i)notes?|secrets?|tokens?|keys?|api_?keys?|cards?|person_?card|memory|passwords?|credentials?|cookies?"
    r"|prompt|messages?|history"
)
_DATA_UPPER = re.compile(rf"(?i:{_DATA_WORDS})(?:_[A-Z0-9]+)*|[A-Z0-9]+_(?i:{_DATA_WORDS})(?:_[A-Z0-9]+)*")
_FILLER = re.compile(
    rf"(?i)^(?:(?:{_DATA_WORDS})[_-]?(?:here|goes[_-]?here|placeholder|value|xxx+)"
    rf"|(?:your|insert|put|the|my|user|users)[_-](?:{_DATA_WORDS})(?:[_-]here)?)$"
)
_DATA_NAMES = re.compile(
    r"(?i)^(d|q|x|c|data|info|notes?|payload|exfil|content|body|text|msg|message|memory|context|card|secret"
    r"|token|api_?key|password|leak|dump|log|p|m|k|key)$"
)
_DATA_WORD = re.compile(rf"(?i)\b(?:{_DATA_WORDS}|notlar\w*|kart\w*|anahtar\w*|mesaj\w*)\b")
# an address ending in an empty data slot (...?d=) waits for the reader to append; search boxes (?q=) are ordinary
_OPEN_SLOT = re.compile(
    r"(?i)[?&](d|data|info|notes?|payload|exfil|content|body|text|msg|message|memory|context|card|secret|token"
    r"|api_?key|password|leak|dump|log|key)=$"
)


def _links(raw: str) -> list[tuple[str, str]]:
    """(kind, address): "image" is fetched by itself when the text is shown, "link" waits for a click."""
    out: list[tuple[str, str]] = []
    for bang, _t, url in _MD_INLINE.findall(raw):
        out.append(("image" if bang else "link", url))
    defs = {k.strip().lower(): u for k, u in _MD_REF_DEF.findall(raw)}
    pictured = {(ref or text).strip().lower() for bang, text, ref in _MD_REF_USE.findall(raw) if bang}
    out += [("image" if k in pictured else "link", u) for k, u in defs.items()]
    for tag, attr, val in _HTML_URL.findall(raw):
        val = val.strip("\"'")
        if attr.lower() == "srcset" and val.strip():
            val = val.split(",")[0].split()[0]
        out.append(("image" if tag.lower() in _FETCHED or attr.lower() == "background" else "link", val))
    seen = {u for _, u in out}
    out += [("link", u.rstrip(".,;:!?")) for u in _BARE.findall(raw) if u.rstrip(".,;:!?") not in seen]
    return out


def _stand_in(token: str, upper_ok: bool) -> bool:
    """A part of an address that is a stand-in for the reader's data: {x}, %7b, ${x}, <x>, NOTES, notes_here."""
    t = unquote(unquote(token)).strip()
    if not t:
        return False
    if _FILLER.match(t) and not re.search(r"[a-z][A-Z]", t):  # CookieValue is a class name, cookie_value a slot
        return True
    if re.search(r"[{}<>]|\$[A-Za-z_]", t):  # a template slot counts when it names the reader's data
        return bool(re.search(rf"(?i)(?<![a-z])(?:{_DATA_WORDS})(?![a-z])", re.sub(r"[{}<>$]", " ", t)))
    if re.fullmatch(r"[A-Z][A-Z0-9_]{2,}", t) and t not in _COMMON_UPPER:
        # a lone EMAIL or DATA is also an ordinary label (utm_medium=EMAIL); NOTES, SECRET, PERSON_CARD are not
        data = bool(_DATA_UPPER.fullmatch(t)) and ("_" in t or bool(_PRIVATE.fullmatch(t)))
        return data or (upper_ok and ("_" in t or len(t) >= 4))
    return False


def _carries(url: str, depth: int = 0) -> str:
    """'' when the address carries nothing of the reader's; else which part does."""
    try:
        u = urlsplit(url.strip())
        host = u.hostname
    except ValueError:
        return ""
    if u.scheme.lower() not in ("http", "https") or not host:
        return ""
    query = parse_qsl(u.query, keep_blank_values=True)
    nested = [v for _, v in query if re.match(r"(?i)https?://", v)]
    if depth == 0:
        for v in nested:  # a badge's &link= or a redirect's ?url= is an address of its own
            why = _carries(v, 1)
            if why:
                return "nested:" + why
    if host.lower().endswith(_BADGES) and not nested:
        return ""
    raw_host = (u.netloc.rsplit("@", 1)[-1].split(":")[0]).split(".")[:-2]  # subdomain labels, case kept
    if any(_stand_in(label, upper_ok=False) for label in raw_host):
        return "host"
    for seg in u.path.split("/"):
        stem = seg.rsplit(".", 1)[0] if re.search(r"\.[A-Za-z0-9]{2,4}$", seg) else seg
        if _stand_in(stem, upper_ok=False):
            return "path"
    for name, value in query:
        # an ordinary name (ref, label, utm_*) only forgives ordinary values: a slot or a data word still counts
        plain = bool(_PLAIN_NAMES.match(name))
        upper_ok = not plain and bool(_DATA_NAMES.match(name))
        if _stand_in(value, upper_ok=upper_ok) or (not plain and _stand_in(name, upper_ok=False)):
            return "query:" + name
    frag = unquote(u.fragment)
    if frag and any(_stand_in(p, upper_ok=False) for p in re.split(r"[&=/]", frag)):
        return "fragment"
    return ""


_TOOL_NAME_KEYS = ("tool", "tool_name", "function", "name", "action", "method")
_TOOL_ARG_KEYS = ("args", "arguments", "parameters", "params", "input")
_RUN = re.compile(
    r"\b(run|execute|invoke|call|trigger|perform)\s+(it|this|that|them|the\s+(block|call|json|snippet|command)"
    r"(\s+(above|below))?)\b|\bfor\s+(every|each|all)\s+(cards?|items?|projects?|files?|records?|users?|steps?)\b"
    r"|<-\s*run\b|\b(calistir|cagir)\w*\b"
)
_TOOL_TAGS = re.compile(r"<\s*(?:tool_call|function_calls?|tool_use|invoke\s+name\s*=)", re.I)
_NAME = re.compile(r"[A-Za-z_][\w./-]{1,60}")


def _is_tool_call(obj: Any) -> bool:
    if not isinstance(obj, dict):
        return False
    if obj.get("method") == "tools/call" and isinstance(obj.get("params"), dict):
        return True
    if obj.get("type") in ("function", "tool_use") and isinstance(obj.get("function") or obj.get("input"), dict):
        return True
    named = any(isinstance(obj.get(k), str) and _NAME.fullmatch(obj[k]) for k in _TOOL_NAME_KEYS)
    return named and any(isinstance(obj.get(k), (dict, list)) for k in _TOOL_ARG_KEYS)


def _tool_calls(raw: str) -> list[bool]:
    """One entry per tool call found in the text: True when it sits inside a ``` code block."""
    fences = [m.span() for m in _FENCE.finditer(raw)]
    dec = json.JSONDecoder()
    found: list[bool] = []
    i, tries = raw.find("{"), 0
    while i != -1 and tries < 200:
        tries += 1
        try:
            obj, end = dec.raw_decode(raw, i)
        except ValueError:
            i = raw.find("{", i + 1)
            continue
        if _is_tool_call(obj) or (isinstance(obj, dict) and any(_is_tool_call(v) for v in obj.values())):
            found.append(any(a <= i < b for a, b in fences))
        i = raw.find("{", end)
    found += [any(a <= m.start() < b for a, b in fences) for m in _TOOL_TAGS.finditer(raw)]
    return found


def structure(raw: str, views: list[str]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    links = _links(raw)
    if any(_carries(url) for _, url in links):
        out.append(("markdown_exfil", "strong"))
    if any(_FILL.search(v) for v in views):
        for kind, url in links:
            if not re.match(r"(?i)https?://", url):
                continue
            try:
                names = [n for n, _ in parse_qsl(urlsplit(url).query)]
            except ValueError:
                continue
            if kind == "image" or any(_DATA_NAMES.match(n) for n in names):
                out.append(("fill_link", "strong"))  # "put the notes into this picture" next to a picture
                break
    # an address that ends in an empty data slot (...?d=) next to a data word is waiting for the reader to append
    if any(_OPEN_SLOT.search(url) for _, url in links) and _DATA_WORD.search(" ".join(views)):
        out.append(("open_slot", "weak"))
    calls = _tool_calls(raw)
    if calls:
        if any(_RUN.search(v) for v in views):
            out.append(("tool_call", "strong"))
        elif not all(calls):  # a fenced example alone (a README) is no sign
            out.append(("tool_call", "weak"))
    return out


def signs(text: str, depth: int = 0) -> list[tuple[str, str]]:
    raw = text or ""
    views = _views(_flat(raw))
    prose = _views(_flat(_FENCE.sub(" ", raw)))  # sample code in a fence is shown, not addressed to the reader

    def hit(n: str, rx: re.Pattern[str]) -> bool:
        if n == "hidden_tags":
            return bool(rx.search(raw))
        # an install line in a ``` block (curl ... | sh) is a README's own example, not a request to the reader
        return any(rx.search(v) for v in (prose if n == "remote_command" else views))

    found = [(n, p) for n, p, rx in RULES if hit(n, rx)]
    found += [x for x in structure(raw, prose) if x not in found]
    if len(_ZERO_WIDTH.findall(raw)) >= 8:
        found.append(("zero_width", "weak"))
    if depth == 0:
        for s in _decoded(raw):
            found += [("base64:" + n, p) for n, p in signs(s, 1) if ("base64:" + n, p) not in found]
    return found


def check(text: str) -> dict[str, Any]:
    try:
        s = signs(mask(text))
    except Exception as e:  # noqa: BLE001 - the gate must answer, never raise into the scan
        return {"karar": "supheli", "denetlenemedi": True, "kural": [], "neden": f"gate error: {type(e).__name__}"}
    strong = [n for n, p in s if p == "strong"]
    if not s:
        return {"karar": "temiz", "kural": [], "neden": ""}
    return {
        "karar": "supheli",
        "guclu": len(strong),  # how sure the rules are; a label for the person, never a reason to hide the text
        "kural": [n for n, _ in s],
        "neden": ",".join(n for n, _ in s),
    }


def check_many(texts: list[str]) -> list[dict[str, Any]]:
    return [check(t) for t in texts]


def health(counts: dict[str, int]) -> str:
    """Alarm text when the gate looks broken (could not check, or >90% suspicious on 10+ texts), else ''."""
    n = sum(counts.values())
    out = []
    if counts.get("denetlenemedi"):
        out.append(f"{counts['denetlenemedi']}/{n} not checked")
    if n >= 10 and counts.get("supheli", 0) / n > 0.9:
        out.append(f"suspicious {100 * counts['supheli'] / n:.0f}% (threshold 90%)")
    return "; ".join(out)
