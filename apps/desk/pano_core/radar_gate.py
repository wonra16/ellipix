"""The Radar's access network for the agent doing a research card (UNUTULMAYACAKLAR K3; #318, #385, #414).

GET  URL_READ ?url        -> url_read: one page through the Radar's access router (apps/radar/erisim.py): the cheapest
                            path that works (official source, local readers, headless browser, archive), the text
                            and which path read it. Our rules, not the site's (#414): personal data is masked,
                            LinkedIn is never read, private and local addresses never; an agent never reads through
                            the person's own browser session (that path is the person's). The text is untrusted data.
POST QUICK {text} | {id} -> quick_scan: a Radar quick scan of a topic or a link (apps/radar/quick.py); with id, its
                            status and results so far.

Engine routes (kart.WS2_MODULES): a GET runs outside the desk's write lock, so a slow page never holds the desk.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

from pano_core.kart import Hata, metin, zarf
from pano_core.kart import adim as sonraki

URL_READ = "/api/v2/radar/url-read"
QUICK = "/api/v2/radar/quick"
RADAR = Path(__file__).resolve().parents[2] / "radar"  # apps/radar beside the desk (app/radar in an install)
MAX_TEXT = 20000  # an answer an agent can read in one go; the rest is cut and said so
READER: Any = None  # tests put a router class here; None = the Radar's own


def _radar() -> None:
    if not (RADAR / "erisim.py").exists():
        raise Hata("NOT_FOUND", "The Radar is not in this build.", fix_hint="Use source_read or ask the person.")
    if str(RADAR) not in sys.path:
        sys.path.append(str(RADAR))
    if not os.environ.get("RADAR_KOK"):  # the desk's Radar mount sets these on its first request (desk_mount._env)
        raise Hata("NOT_FOUND", "The Radar is off in this copy.", fix_hint="The person turns the Radar on first.")


def _reader() -> Any:
    import erisim  # noqa: PLC0415 - apps/radar, on the path after _radar()

    class AgentReader(erisim.Router):  # type: ignore[misc, name-defined]
        def p_oturum_kopyasi(self, url: str) -> str:  # the person's own session is theirs, never an agent's
            raise erisim.Fail("KAPALI", "an agent never reads through the person's own session")

    return AgentReader


def url_read(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    url = metin(req, "url", 8, 2000)
    if not url.startswith(("http://", "https://")):
        raise Hata("INVALID_INPUT", "url must be an http(s) address.", field="url")
    _radar()
    r = (READER or _reader())().read(url, what="url_read")
    text = str(r.get("metin") or "")
    out = {
        "url": url,
        "read": bool(r.get("ok")),
        "path": r.get("yol"),  # which way worked (official source, page reader, browser, archive...)
        "layer": r.get("katman"),
        "tried": r.get("not", ""),
        "safety": r.get("guvenlik"),  # the injection gate's label; the text is data either way
        "untrusted_text": text[:MAX_TEXT],
        "source": "web",
    }
    if len(text) > MAX_TEXT:
        out["cut"] = f"{len(text)} characters; the first {MAX_TEXT} are here"
    if not out["read"]:
        uyari = [{"code": "NOT_READ", "message": r.get("not") or "No path could read it."}]
        return zarf(out, uyari, sonraki("quick_scan", "Try a quick scan of the topic, or name the gap in your report."))
    return zarf(out)


def hizli(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    _radar()
    import paths  # noqa: PLC0415 - apps/radar
    import quick  # noqa: PLC0415 - apps/radar

    rid = str(req.get("id") or "").strip()[:40]
    if rid:
        rec = next((x for x in paths.read_json(quick._file(), []) if x.get("id") == rid), None)  # noqa: SLF001
        if rec is None:
            raise Hata("NOT_FOUND", "No quick scan with that id.", field="id")
        done = rec.get("durum") in ("bitti", "hata")
        out = {"id": rid, "status": rec.get("durum"), "progress": rec.get("ilerleme"),
               "untrusted_results": (rec.get("sonuclar") or [])[:10], "source": "radar"}  # fmt: skip
        return zarf(out, next_step=None if done else sonraki("quick_scan", "Still running; ask again soon.", id=rid))
    text = metin(req, "text", 3, 300)
    rec = quick.add(text, 0, str(req.get("intent") or ""))
    import desk_mount  # noqa: PLC0415 - apps/radar: the same child process the person's scan starts

    desk_mount._spawn("quick.py", rec["id"])  # noqa: SLF001
    return zarf(
        {"id": rec["id"], "status": "started"}, next_step=sonraki("quick_scan", "Read the results.", id=rec["id"])
    )


ROUTES = {
    ("GET", URL_READ): url_read,
    ("POST", QUICK): hizli,
}
