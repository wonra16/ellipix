"""A quick scan's question handed to the person's connected agent: it researches with its own tools and the answer, with
its links, joins the scan's record. The Radar has no general web search of its own unless the person set SearXNG; an
agent
has one. Started by the person's click, or by the agent they chose for quick scans in Settings > Radar; read only (an
unattended run cannot ask), on their own subscription.
"""

from __future__ import annotations

import threading
import time
from typing import Any

from pano_core.kart import Hata, insan_sart, metin, zarf

LIMIT_S = 1800  # quick.AGENT_LIMIT_S: past this the card stops saying "running"


def _agent(store: Any) -> dict[str, Any] | None:
    """An agent app that can run now (a missing connection only drops our tools): the one chosen for quick scans, then
    the desk's pick. An API model is left out: it has no web tools, so it would answer from memory."""
    from pano_core import dispatch  # noqa: PLC0415 - dispatch imports the whole agent layer

    can = [t for t in dispatch.takilar(store) if t["tur"] == "cli" and (t["hazir"] or t.get("neden") == "bagla")]
    import session  # noqa: PLC0415 - beside quick, on the path the same way

    chosen = session.scan_agents()["hizli"]
    pick = str(dispatch.ayar(store).get("secim") or "")
    want = ("cli:" + {"claude": "claude_code"}.get(chosen, chosen), pick)
    return next((t for w in want for t in can if t["id"] == w), can[0] if can else None)


def arastir(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST {id, dil}: the agent researches this scan's question; the page reads the result from the scan's record."""
    insan_sart(actor, "start an agent research")
    from pano_core import dispatch  # noqa: PLC0415

    try:
        import quick  # noqa: PLC0415 - the Radar ships beside the desk (server.py puts it on the path)
    except ImportError:
        raise Hata("NOT_FOUND", "The Radar is not in this install.") from None
    rid, lang = metin(req, "id", 3, 40), "en" if req.get("dil") == "en" else "tr"
    rec = quick.record(rid)
    if rec is None:
        raise Hata("NOT_FOUND", "No such scan.")
    t = _agent(store)
    if t is None:
        return zarf({"yok": True, "not": quick.agent_none(lang)})
    gorunen = {"kod": "arastirma", "baslik": str(rec.get("metin") or "")[:200]}
    o = dispatch._baslat(
        store,
        actor,
        t,
        quick.agent_brief(rec, lang),
        gizli=False,
        rol="arastirma",
        kart="radar:" + rid,
        gorunen=gorunen,
    )
    quick.agent_started(rid, t["ad"])

    def wait() -> None:
        try:
            end = time.monotonic() + LIMIT_S
            while not o.bekle(1.0):
                if o.durum == "hazir" or time.monotonic() > end:  # Claude Code waits for a next turn: one turn here
                    o.durdur()
                    o.bekle(30)
                    break
            res = o.sonuc or {}
            if res and not res.get("hata"):
                quick.agent_answer(rid, str(res.get("metin") or ""), t["ad"], lang)
            else:
                quick.agent_failed(rid, t["ad"], dispatch._bitis_kodu(o) or "", lang)
        except Exception:  # noqa: BLE001 - the scan's card must never stay "running"
            quick.agent_failed(rid, t["ad"], "", lang)

    threading.Thread(target=wait, name="radar-agent", daemon=True).start()
    return zarf({"oturum": o.id, "ajan": t["ad"]})


ROUTES = {("POST", "/api/v2/radar-agent"): arastir}
