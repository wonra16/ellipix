"""ADR 0003: the routes an agent may reach on the desk (deny by default; server.Handler.agent_gate).

Audit Tur 10, third pass: three audits each found a new route that gave a cloud agent private work, because the filter
was something each route had to remember. Now a caller without the person's cookie (an agent with a key, or nothing)
reaches only the routes below; every other one answers 403 AJAN_YOLU_DEGIL before any route code runs, and every
answer to an agent goes through the one sensitivity filter (kart.ajana_suz).
"""

from __future__ import annotations

import re

from pano_core.route_aliases import internal


# ADR 0003 (audit Tur 10, third pass): deny by default. A caller without the person's cookie (an agent with a key, or
# nothing) reaches only these routes; every other one answers 403 AJAN_YOLU_DEGIL before any route code runs, and
# every answer here goes through the one sensitivity filter (kart.ajana_suz in send). Each entry says why an agent
# needs it; tests/contract/test_ajan_kapisi.py holds this list to what the MCP tools call and ADR 0003's table.
def rotalar() -> dict[tuple[str, str], str]:
    """(method, path) -> why an agent needs it."""
    return {
        ("GET", "/"): "goes to the face; no data",
        ("GET", "/index.html"): "goes to the face; no data",
        ("GET", "/v2"): "the face's empty shell; the person's cookie comes only with a real page load",
        ("GET", "/v2/"): "the same shell",
        ("GET", "/healthz"): "is the desk up (launcher, runtime)",
        ("GET", "/health"): "the same",
        ("GET", "/favicon.ico"): "browser tab icon; no data",
        ("GET", "/api/v2/kimlik"): "the local runtime: is this the desk for my data folder (a hash only)",
        ("GET", "/api/v2/kim"): "who am I (G-01, answered while a connection is off)",
        # the MCP tools (apps/mcp/src/rota_mcp/backend.ROUTES and the calls next to it)
        ("GET", "/api/v2/oturum"): "session_info",
        ("GET", "/api/v2/sonraki"): "next_action",
        ("GET", "/api/v2/kart/getir"): "item_get",
        ("GET", "/api/v2/kart"): "work_list",
        ("GET", "/api/v2/butce"): "budget_estimate",
        ("GET", "/api/v2/gelen"): "inbox_list",
        ("GET", "/api/v2/uyan"): "wait_for_event",
        ("GET", "/api/v2/kisi-karti"): "person_card_get",
        ("GET", "/api/v2/kart/oneri"): "connections_suggest",
        ("GET", "/api/v2/uretim/durum"): "production_status",
        ("GET", "/api/v2/kaynak"): "source_read (#427)",
        ("GET", "/api/v2/tuval/kroki"): "sketch_read (Tur 16: the drawing as a picture + element list)",
        ("GET", "/api/v2/baglantilar/kapi"): "the MCP gate: may this connection call this tool",
        ("GET", "/api/v2/radar/onemli"): "radar_search",
        ("GET", "/api/v2/radar/xmasa"): "x_desk_today, x_desk_drafts, x_desk_measure (#457, read only)",
        ("GET", "/api/v2/arac-onayli"): "the launcher's approved tool prints (#3; no text)",
        ("GET", "/api/v2/yontem/haklar"): "the method skills' rights (#415)",
        ("GET", "/api/v2/yontem/adim"): "one method step under a lease (#415)",
        ("POST", "/api/v2/rehber"): "guide_get",
        ("POST", "/api/v2/plan/taslak"): "plan_create",
        ("POST", "/api/v2/plan/cita"): "plan_examples_add (audit Tur 13: examples only; plan/onayla is the person's)",
        ("POST", "/api/v2/kosu"): "run_log_add (pillar 2: which card ran a step and how it ended)",
        ("GET", "/api/v2/kosu/birlestir"): "merge_gate (pillar 2: which planned parts are still waiting)",
        ("POST", "/api/v2/yonetmen/istem"): "director_prompt_log (U4: a shot's prompt, house rules checked)",
        ("POST", "/api/v2/yonetmen/cekim"): "director_take_log (U4: one take of a logged prompt)",
        ("GET", "/api/v2/yonetmen/gunluk"): "director_log (U4: the project's prompts and takes)",
        ("GET", "/api/v2/kok"): "root_read (T16: the project's root record; a card of the project held)",
        ("POST", "/api/v2/kok/kaydet"): "root_save (T16: a new root version; outdated cards are marked)",
        ("POST", "/api/v2/yapim/olustur"): "delivery_build (T16, #451: the production file; a card held)",
        ("GET", internal("/api/v2/project/view")): "project_view (Nosferatu run: the project as the person sees it)",
        ("POST", internal("/api/v2/card/delivery-note")): "delivery_note_add (a dated note; on a done item a fix)",
        ("POST", "/api/v2/kart/alma"): "work_claim",
        ("POST", "/api/v2/kart/adim"): "step_submit",
        ("POST", "/api/v2/kart/teslim"): "work_submit",
        ("POST", "/api/v2/kart/kontrol"): "review_note (U1: a separate reviewer; never the agent that produced it)",
        ("POST", "/api/v2/kart/teslim-dene"): "deliverable_check (d3: opens the delivery; package tests: person only)",
        (
            "POST",
            "/api/v2/kart/duzelt-uygula",
        ): "fix_apply (U2: only the shot the person pointed at; /kart/duzelt is theirs)",
        ("POST", "/api/v2/kart/devir"): "work_handoff",
        ("POST", "/api/v2/soru"): "human_ask",
        ("POST", "/api/v2/onarim"): "repair_match",
        ("POST", "/api/v2/kanit/itiraz"): "review_recheck",
        ("POST", "/api/v2/kart/not"): "note_add",
        ("POST", "/api/v2/gelen/okundu"): "inbox_ack",
        ("POST", "/api/v2/kart/yeni"): "work_create",
        ("POST", "/api/v2/kart/guncelle"): "work_update",
        ("POST", "/api/v2/tuval/oneri"): "canvas_propose",
        ("POST", "/api/v2/kisi-karti/oneri"): "person_card_propose",
        ("POST", "/api/v2/kart/iz"): "trace_add",
        ("POST", "/api/v2/radar/xmasa/hazirla"): "x_desk_prepare (#457): drafts through the gates; never posts",
        ("POST", "/api/v2/uretim/baslat"): "production_start",
        ("GET", "/api/v2/getir/araclar"): "own_tools_list: the brought tools the person turned on (#444)",
        ("GET", "/api/v2/capability-search"): "capability_search: the shipped catalog and the person's sources (read)",
        ("POST", "/api/v2/sounds/search"): "sound_search: read only, the sounds on this computer with their licence",
        ("POST", "/api/v2/connection-propose"): "connection_propose: one Connect / Not needed question; never connects",
        ("GET", "/api/v2/radar/url-read"): "url_read (K3): one page through the Radar access router; never own session",
        ("POST", "/api/v2/radar/quick"): "quick_scan (K3): a Radar quick scan of a topic or link, and its results",
        (
            "POST",
            "/api/v2/getir/cagir",
        ): "own_tool_call: one call through getir.cagri_kapisi; a write needs the sealed yes",
        # nothing else (Tur 11 G1/G2): the old desk writes (/api/adim, /api/not, ...) are the person's face and an agent
        # writes through the tools above; Radar's extension routes pass the gate by their own key (token_path)
    }


# the face's script and style files: no data; the cloud fetches them without a cookie for its sign-in page
STATIK = re.compile(r"/v2/(bolumler/)?[a-z0-9-]+\.(js|css)")
# the person's pages besides /v2: a browser opening one without the cookie yet (a bookmark, a new tab) is sent back to
# the same address with the cookie, by the rule /v2 itself uses; never served to an agent (they hold project data)
SAYFALAR = frozenset({"/v2/tuval.html", "/ses", "/ses.html", "/toplanti", "/toplanti.html"})
