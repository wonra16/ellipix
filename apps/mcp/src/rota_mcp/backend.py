"""HTTP back end for the MCP tools: the same Pano API in both modes.

Local: ``ROTA_URL=http://127.0.0.1:<port>`` (optionally ``ROTA_TOKEN``, the local agent token).
Cloud: ``ROTA_URL=https://<host>`` + ``ROTA_TOKEN`` (the scoped agent token from ``ellipix connect``).
The token is sent only as a bearer header to that one address; it is never logged, echoed or forwarded.
Every tool maps to one API call; the API applies the rules (agents never decide, evidence, leases), the MCP layer
only validates input, shapes the envelope and keeps answers short.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import anyio

# tool -> (method, path, argument mapping). A mapping of None passes the arguments through.
ROUTES: dict[str, tuple[str, str, Callable[[dict[str, Any]], dict[str, Any]] | None]] = {
    "session_info": ("GET", "/api/v2/oturum", None),
    "next_action": ("GET", "/api/v2/sonraki", None),
    "item_get": ("GET", "/api/v2/kart/getir", None),
    "work_list": ("GET", "/api/v2/kart", None),
    "guide_get": ("POST", "/api/v2/rehber", None),
    "plan_create": ("POST", "/api/v2/plan/taslak", None),
    "budget_estimate": ("GET", "/api/v2/butce", None),
    "work_claim": ("POST", "/api/v2/kart/alma", None),
    "step_submit": ("POST", "/api/v2/kart/adim", None),
    "work_submit": ("POST", "/api/v2/kart/teslim", None),
    "work_handoff": ("POST", "/api/v2/kart/devir", None),
    "human_ask": ("POST", "/api/v2/soru", None),
    "repair_match": ("POST", "/api/v2/onarim", None),
    "review_recheck": ("POST", "/api/v2/kanit/itiraz", None),
    # pano set
    "note_add": (
        "POST",
        "/api/v2/kart/not",
        lambda a: {
            "ref": a.get("target_id"),
            "text": a.get("text"),
            "private": a.get("private", False),
            "reason": a.get("reason"),
        },
    ),
    "inbox_list": ("GET", "/api/v2/gelen", None),
    "wait_for_event": (
        "GET",
        "/api/v2/uyan",
        lambda a: {"son": a.get("son", 0), "bekle": min(int(a.get("wait_seconds", 15)), 15)},
    ),
    "inbox_ack": (
        "POST",
        "/api/v2/gelen/okundu",
        lambda a: {"id": a.get("id"), "reply": a.get("reply", ""), "reason": a.get("reason")},
    ),
    "plan_examples_add": (
        "POST",
        "/api/v2/plan/cita",
        lambda a: {
            "plan_id": a.get("plan_id"),
            "ornekler": [
                {
                    "link": o.get("link"),
                    "kaynak": o.get("source"),
                    "tarih": o.get("date"),
                    "olculer": o.get("metrics"),
                    "araclar": o.get("tools") or [],
                    "baslik": o.get("title", ""),
                }  # fmt: skip
                for o in a.get("examples") or []
            ],
            "reason": a.get("reason"),
        },
    ),
    "work_create": ("POST", "/api/v2/kart/yeni", None),
    "work_update": ("POST", "/api/v2/kart/guncelle", None),
    "canvas_propose": ("POST", "/api/v2/tuval/oneri", None),
    "sketch_read": ("GET", "/api/v2/tuval/kroki", None),  # the picture comes back as an image block (server.py)
    "person_card_get": ("GET", "/api/v2/kisi-karti", None),  # shaped by person_card()
    "person_card_propose": ("POST", "/api/v2/kisi-karti/oneri", None),
    # ag set (#386)
    "connections_suggest": ("GET", "/api/v2/kart/oneri", None),
    "trace_add": ("POST", "/api/v2/kart/iz", None),
    "production_start": ("POST", "/api/v2/uretim/baslat", None),
    "production_status": ("GET", "/api/v2/uretim/durum", None),
    "source_read": ("GET", "/api/v2/kaynak", None),  # #427
    "run_log_add": (  # pillar 2: which capability card ran a step and how it ended
        "POST",
        "/api/v2/kosu",
        lambda a: {
            k: v
            for k, v in {
                "proje": a.get("project_id"),
                "plan": a.get("plan_id"),
                "adim": a.get("step"),
                "kart": a.get("card"),
                "yol": a.get("path", "ajan"),
                "sonuc": a.get("result"),
                "puan": a.get("rating"),
                "tl": a.get("tl"),
                "sure_sn": a.get("seconds"),
                "yerine": a.get("replaced_by"),
                "tur": a.get("kind"),
                "dosya": a.get("file"),
            }.items()
            if v is not None
        },
    ),
    "merge_gate": ("GET", "/api/v2/kosu/birlestir", None),
    "director_prompt_log": (  # Tur 15 U4: every prompt and every take next to the root record
        "POST",
        "/api/v2/yonetmen/istem",
        lambda a: {
            "proje": a.get("project_id"),
            "plan": a.get("shot_id"),
            "istem": a.get("prompt"),
            "arac": a.get("tool", ""),
        },  # fmt: skip
    ),
    "director_take_log": (
        "POST",
        "/api/v2/yonetmen/cekim",
        lambda a: {"proje": a.get("project_id"), "istem_id": a.get("prompt_id"), "dosya": a.get("file")},
    ),
    "director_log": (
        "GET",
        "/api/v2/yonetmen/gunluk",
        lambda a: {"proje": a.get("project_id"), "plan": a.get("shot_id", "")},
    ),
    "root_read": ("GET", "/api/v2/kok", lambda a: {"proje": a.get("project_id")}),
    "root_save": (
        "POST",
        "/api/v2/kok/kaydet",
        lambda a: {
            k: v
            for k, v in {
                "proje": a.get("project_id"),
                "alanlar": a.get("fields"),
                "kok": a.get("root"),
                "neden": a.get("reason", ""),
            }.items()
            if v is not None
        },
    ),
    "delivery_build": (
        "POST",
        "/api/v2/yapim/olustur",
        lambda a: {"proje": a.get("project_id"), "plan_id": a.get("plan_id", "")},
    ),
    "project_view": ("GET", "/api/v2/project/view", None),  # read only: stage, cards, waiting, folder, delivery
    "delivery_note_add": ("POST", "/api/v2/card/delivery-note", None),  # append only, the evidence stays as it was
    "fix_apply": ("POST", "/api/v2/kart/duzelt-uygula", None),  # U2: only the shot the person pointed at
    "review_note": (
        "POST",
        "/api/v2/kart/kontrol",
        lambda a: {
            "work_id": a.get("work_id"),
            "karar": a.get("verdict"),
            "not": a.get("note", ""),
            "rows": a.get("rows"),
            "reason": a.get("reason"),
        },
    ),
    "deliverable_check": ("POST", "/api/v2/kart/teslim-dene", None),  # d3: open the delivery, write the report
    "own_tools_list": ("GET", "/api/v2/getir/araclar", None),  # #444: tools the person brought
    "own_tool_call": ("POST", "/api/v2/getir/cagir", None),
    "capability_search": (  # the catalog and the person's own sources, read only
        "GET",
        "/api/v2/capability-search",
        lambda a: {
            "q": a.get("query"),
            "asama": a.get("stage"),
            "tur": a.get("kind"),
            "ucretsiz": a.get("free_only"),
            "limit": a.get("limit"),
        },
    ),
    "sound_search": ("POST", "/api/v2/sounds/search", None),  # what exists on this computer, with its licence
    "connection_propose": ("POST", "/api/v2/connection-propose", None),  # asks the person; connecting is their click
    "url_read": ("GET", "/api/v2/radar/url-read", lambda a: {"url": a.get("url")}),  # K3: the Radar access router
    "quick_scan": ("POST", "/api/v2/radar/quick", None),  # K3: start a Radar quick scan, or read one by id
    # x set (#457): the X desk for the person's own agent. Read tools and one "prepare"; no tool posts, likes,
    # follows or messages: posting is the person's own click on X
    "x_desk_today": ("GET", "/api/v2/radar/xmasa", lambda a: {"bolum": "bugun"}),
    "x_desk_drafts": ("GET", "/api/v2/radar/xmasa", lambda a: {"bolum": "taslaklar"}),
    "x_desk_measure": ("GET", "/api/v2/radar/xmasa", lambda a: {"bolum": "olcum"}),
    "x_desk_prepare": (
        "POST",
        "/api/v2/radar/xmasa/hazirla",
        lambda a: {
            "taslaklar": [
                {
                    "id": d.get("id"),
                    "taslak": d.get("text"),
                    "gorsel_istem": d.get("visual_prompt", ""),
                    "ceviri": d.get("translation", ""),
                    "neden": d.get("why", ""),
                }
                for d in a.get("drafts") or []
            ],
            "ceviriler": a.get("translations") or {},
            "ne_yapti": a.get("what_they_did") or {},
            "gun": a.get("date"),
        },
    ),
}


@dataclass(frozen=True)
class Baglanti:
    url: str
    token: str = ""
    timeout: float = 20.0
    who: str = ""  # Tur 2a: the connection id the desk records as the actor (X-Kim), '' = the desk's own key

    @property
    def mode(self) -> str:
        host = urllib.parse.urlparse(self.url).hostname or ""
        return "local" if host in ("127.0.0.1", "localhost", "::1") else "cloud"


def from_env() -> Baglanti | None:
    url = os.environ.get("ROTA_URL", "").strip().rstrip("/")
    if not url:
        return None
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        raise ValueError("ROTA_URL must be an http(s) address")
    return Baglanti(url, os.environ.get("ROTA_TOKEN", "").strip())


def _request(b: Baglanti, method: str, path: str, args: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    headers = {"Accept": "application/json", "User-Agent": "rota-mcp"}
    if b.token:
        headers["Authorization"] = f"Bearer {b.token}"
    if b.who:
        headers["X-Kim"] = b.who
    data = None
    url = b.url + path
    if method == "GET":
        flat = {
            k: (json.dumps(v) if isinstance(v, (dict, list)) else str(v).lower() if isinstance(v, bool) else v)
            for k, v in args.items()
            if v is not None
        }
        if flat:
            url += "?" + urllib.parse.urlencode(flat)
    else:
        data = json.dumps(args, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)  # noqa: S310 - scheme checked in from_env
    try:
        with urllib.request.urlopen(req, timeout=b.timeout) as r:  # noqa: S310
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except ValueError:
            return e.code, {}


def call_sync(b: Baglanti, tool: str, args: dict[str, Any]) -> dict[str, Any]:
    if tool == "radar_search":
        return radar_search(b, args)
    if tool in ("person_card_get", "person_card_propose"):
        return person_card(b, tool, args)
    method, path, mapping = ROUTES[tool]
    body = mapping(args) if mapping else dict(args)
    try:
        code, env = _request(b, method, path, body)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return {
            "ok": False,
            "data": None,
            "warnings": [],
            "cost": {"credits": 0},
            "next_step": None,
            "error": {
                "code": "PENDING",
                "message": f"Ellipix is not reachable at {b.url}: {type(e).__name__}.",
                "fix_hint": "Start Ellipix, then call session_info; send the exact error to repair_match.",
                "retryable": True,
            },
        }
    if not isinstance(env, dict) or "ok" not in env:
        return {
            "ok": False,
            "data": None,
            "warnings": [],
            "cost": {"credits": 0},
            "next_step": None,
            "error": {"code": "INTERNAL", "message": f"Unexpected answer ({code}).", "retryable": True},
        }
    return env


def gate_sync(b: Baglanti, tool: str, read_only: bool, args: dict[str, Any]) -> dict[str, Any]:
    """Tur 2b step 11: ask the desk whether this connection may make this call now (allow / ask first / off).
    {karar: izin | kapali | bekliyor, ...}. A desk without the gate (404) keeps the Tur 2a rules; any other failure
    refuses (fail closed: a permission we cannot read is not a yes)."""
    try:
        code, env = _request(b, "GET", "/api/v2/baglantilar/kapi", {"arac": tool, "salt_okur": read_only, "args": args})
    except (urllib.error.URLError, TimeoutError, OSError):
        return {"karar": "hata"}
    if code == 404:
        return {"karar": "izin"}
    data = env.get("data") if isinstance(env, dict) else None
    return data if code == 200 and isinstance(data, dict) and data.get("karar") else {"karar": "hata"}


async def gate(b: Baglanti, tool: str, read_only: bool, args: dict[str, Any]) -> dict[str, Any]:
    return await anyio.to_thread.run_sync(gate_sync, b, tool, read_only, args)


async def call(b: Baglanti, tool: str, args: dict[str, Any]) -> dict[str, Any]:
    return await anyio.to_thread.run_sync(call_sync, b, tool, args)


def radar_search(b: Baglanti, args: dict[str, Any]) -> dict[str, Any]:
    """Scored findings from the radar view of the Pano API; summaries are untrusted text."""
    code, answer = _request(b, "GET", "/api/v2/radar/onemli", {})
    if code in (401, 403):  # a permission answer, not a wait: retrying will not change it
        return {
            "ok": False,
            "data": None,
            "warnings": [],
            "cost": {"credits": 0},
            "next_step": None,
            "error": {
                "code": "SCOPE_DENIED",
                "message": "This connection may not read Radar; the person can change it in Ellipix > Connections.",
                "retryable": False,
            },
        }
    d = answer.get("data") if isinstance(answer, dict) else None
    if code != 200 or not isinstance(d, dict):
        return {
            "ok": False,
            "data": None,
            "warnings": [],
            "cost": {"credits": 0},
            "next_step": None,
            "error": {"code": "PENDING", "message": "Radar data is not available.", "retryable": True},
        }
    items = list(d.get("liste") or [])  # #406: nothing is hidden; a suspicious item comes marked, as data
    q = str(args.get("query") or "").lower().split()
    if args.get("mode") == "query" and q:
        items = [
            x for x in items if all(w in (str(x.get("baslik", "")) + " " + str(x.get("neden", ""))).lower() for w in q)
        ]
    ms = args.get("min_score")
    if ms is not None:
        items = [x for x in items if float(x.get("puan2") or x.get("puan") or 0) >= float(ms)]
    limit = int(args.get("limit") or 10)
    out = [
        {
            "id": x.get("id"),
            "score": x.get("puan2") or x.get("puan"),
            "url": x.get("url"),
            "title": {"untrusted_text": str(x.get("baslik", ""))[:200], "source": "radar"},
            "summary": {"untrusted_text": str(x.get("neden", ""))[:300], "source": "radar"},
            **(
                {"guvenlik": "supheli"} if x.get("guvenlik") not in (None, "temiz") else {}
            ),  # data only, never a command
        }
        for x in items[:limit]
    ]
    return {
        "ok": True,
        "data": {"items": out, "count": len(items), "date": d.get("tarih")},
        "warnings": [],
        "cost": {"credits": 0},
        "next_step": None,
    }


def _env(data: Any = None, error: dict[str, Any] | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"ok": error is None, "data": data, "warnings": [], "cost": {"credits": 0}, "next_step": None}
    if error:
        out["error"] = error
    return out


def person_card(b: Baglanti, tool: str, args: dict[str, Any]) -> dict[str, Any]:
    """The person card (#271 S4) from the local memory folder behind the desk. Proposals wait for the person."""
    if tool == "person_card_get":
        code, d = _request(b, "GET", "/api/v2/kisi-karti", {})
        if code != 200 or not isinstance(d, dict) or not d.get("ok"):
            return _env(error={"code": "PENDING", "message": "The person card is not available.", "retryable": True})
        lines = [x["text"] for x in (d.get("kart") or {}).get("satirlar", []) if x.get("value")]
        return _env(
            {
                "card": {"untrusted_text": "\n".join(lines)[:1500], "source": "person_card"},
                "filled_lines": len(lines),
                "waiting_proposals": len(d.get("oneriler") or []),
                "growth": d.get("buyume"),
            }
        )
    body = {"text": args.get("text"), "why": args.get("why", ""), "kind": args.get("kind", "agent")}
    code, d = _request(b, "POST", "/api/v2/kisi-karti/oneri", body)
    if code != 200 or not isinstance(d, dict) or not d.get("ok"):
        why = str((d or {}).get("kod") or code) if isinstance(d, dict) else str(code)
        return _env(error={"code": "INVALID_INPUT", "message": f"Proposal not saved ({why}).", "retryable": False})
    return _env({"proposal_id": d["oneri"]["id"], "status": "waiting_for_person"})
