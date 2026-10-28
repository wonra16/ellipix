"""MCP contract tests through the real SDK client: in-process, stdio subprocess, and Streamable HTTP."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import anyio
import pytest
from jsonschema import Draft202012Validator
from mcp import Client, StdioServerParameters
from mcp.shared.exceptions import MCPError
from rota_mcp.server import PENDING_PREFIX, REAL_TOOLS, build_server, call, list_tool_objects
from rota_shared.contract import CORE_TOOL_NAMES, TOOLS_BY_NAME
from rota_shared.envelope import ENVELOPE_SCHEMA

pytestmark = pytest.mark.redline
ENVELOPE = Draft202012Validator(ENVELOPE_SCHEMA)

# One minimal valid call per tool (MCP-MIMARISI-v2 sec. 4.5: one valid + one invalid per core tool).
VALID: dict[str, dict[str, Any]] = {
    "session_info": {},
    "next_action": {"context": "resume"},
    "item_get": {"id": "job_77x"},
    "work_list": {"scope": "projects", "status": "active"},
    "radar_search": {"mode": "query", "query": "video model pricing", "days": 7, "min_score": 7},
    "guide_get": {"intent": "build an MCP server for my notes app"},
    "plan_create": {"goal": "60-second Turkish launch video for a new model", "kind": "video", "reason": "Owner asked"},
    "budget_estimate": {"target": "pln_9"},
    "work_claim": {
        "work_id": "wrk_12",
        "action": "claim",
        "paths": ["src/server/**"],
        "reason": "First item in my queue",
    },
    "step_submit": {
        "card_id": "crd_8f2",
        "step_id": "s2",
        "attempt_token": "at_x1",
        "output": {"hooks": ["a"]},
        "reason": "Step two output ready",
    },
    "work_submit": {
        "work_id": "wrk_12",
        "lease_id": "ls_3",
        "evidence": [{"criterion_id": "k1", "type": "test", "value": "12 passed"}],
        "reason": "Card complete",
    },
    "work_handoff": {
        "work_id": "wrk_12",
        "summary": "Tone not decided",
        "tried": ["two drafts"],
        "reason": "Blocked for a day",
    },
    "human_ask": {
        "kind": "approval",
        "approval": {"action": "radar_scan", "payload": {"limit": 20}},
        "reason": "Owner asked for a scan",
    },
    "repair_match": {
        "error_text": "MCP error -32000: Connection closed",
        "env": {"os": "windows", "client": "claude_code"},
    },
    "review_recheck": {"target_id": "rpt_31", "claim": "Tool X has a free plan", "reason": "User disputes the claim"},
}
INVALID: dict[str, dict[str, Any]] = {
    "session_info": {"x": 1},
    "next_action": {"context": "later"},
    "item_get": {"id": "../etc/passwd"},
    "work_list": {"limit": 500},
    "radar_search": {"query": "x" * 81},
    "guide_get": {"open_card": True},  # neither intent nor guide_id
    "plan_create": {"goal": "make a plan for something big"},  # missing reason
    "budget_estimate": {"mode": "quantum"},
    "work_claim": {"work_id": "wrk_12", "action": "claim", "paths": ["C:/Users/x"], "reason": "Absolute path test"},
    "step_submit": {"card_id": "crd_8f2", "reason": "missing fields here"},
    "work_submit": {"work_id": "wrk_12", "lease_id": "ls_3", "evidence": [], "reason": "No evidence at all"},
    "work_handoff": {
        "work_id": "wrk_12",
        "summary": "x",
        "tried": ["1", "2", "3", "4", "5", "6"],
        "reason": "Too many tries",
    },
    "human_ask": {
        "kind": "decision",
        "decision": {"question": "Pick?", "options": ["only one"]},
        "reason": "Needs two options",
    },
    "repair_match": {"error_text": "boom", "env": {"os": "beos", "client": "x"}},
    "review_recheck": {"target_id": "rpt_31", "claim": "hi", "reason": "short"},
}


def test_fixture_tables_cover_every_tool() -> None:
    assert set(VALID) == set(INVALID) == set(CORE_TOOL_NAMES)


@pytest.mark.parametrize("name", CORE_TOOL_NAMES)
def test_valid_call_returns_envelope(name: str) -> None:
    body, is_error = call(name, VALID[name])
    ENVELOPE.validate(body)
    assert list(body)[:5] == ["ok", "data", "warnings", "cost", "next_step"]
    if name == "session_info":  # the only tool that can answer without a workspace behind it
        assert not is_error and body["data"]["mode"] == "standalone"
        assert body["warnings"][0]["code"] == "NOT_CONNECTED"
    else:  # audit Y4: never ok=true for a tool that did nothing
        assert is_error and body["error"]["code"] == "PENDING" and body["error"]["fix_hint"]
    if body["next_step"]:
        assert body["next_step"]["tool"] in TOOLS_BY_NAME


@pytest.mark.parametrize("name", CORE_TOOL_NAMES)
def test_invalid_call_is_tool_error_without_side_effect(name: str) -> None:
    body, is_error = call(name, INVALID[name])
    assert is_error and body["ok"] is False
    assert body["error"]["code"] == "INVALID_INPUT" and body["error"]["retryable"] is True
    ENVELOPE.validate(body)


def test_human_ask_never_pretends_someone_is_waiting() -> None:
    body, is_error = call("human_ask", VALID["human_ask"])
    assert is_error and body["data"] is None and body["error"]["code"] == "PENDING"
    assert "nobody will see" in body["error"]["message"]


def test_in_preparation_tools_say_so_in_the_listing() -> None:
    tools = {t.name: t for t in list_tool_objects()}
    assert sorted(n for n, t in tools.items() if not t.description.startswith(PENDING_PREFIX)) == sorted(REAL_TOOLS)


def test_in_process_client_lists_deterministically_and_calls() -> None:
    async def scenario() -> None:
        async with Client(build_server()) as client:
            first = await client.list_tools()
            second = await client.list_tools()
            names = [t.name for t in first.tools]
            assert names == list(CORE_TOOL_NAMES) == [t.name for t in second.tools]
            for tool in first.tools:
                assert tool.output_schema is None  # list budget; answers are validated server-side
                assert tool.annotations is not None and tool.annotations.destructive_hint is False
            ok = await client.call_tool("session_info", {})
            assert ok.is_error is False and ok.structured_content is not None
            assert json.loads(ok.content[0].text) == ok.structured_content  # type: ignore[union-attr]
            bad = await client.call_tool("item_get", {"id": "nope"})
            assert bad.is_error is True and bad.structured_content["error"]["code"] == "INVALID_INPUT"  # type: ignore[index]
            with pytest.raises(MCPError):
                await client.call_tool("approve_everything", {})

    anyio.run(scenario)


def test_stdio_in_turkish_path_with_spaces_and_clean_stdout(tmp_path: Path) -> None:
    """Agnogad lesson: runs from a non-ASCII, spaced folder; stdout carries JSON-RPC only (OK-001)."""
    cwd = tmp_path / "ğüşİı klasör"
    cwd.mkdir()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}

    # 1) Raw bytes: the first byte the server writes in reply to a request must be '{'.
    init = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}},
    }
    proc = subprocess.run(  # noqa: S603 - fixed argv, our own module
        [sys.executable, "-I", "-m", "rota_mcp"],
        input=(json.dumps(init) + "\n").encode(),
        capture_output=True,
        cwd=cwd,
        env=env,
        timeout=60,
        check=False,
    )
    assert proc.stdout[:1] == b"{", (proc.stdout[:200], proc.stderr[-500:])
    for line in proc.stdout.splitlines():
        json.loads(line)  # every stdout line is JSON

    # 2) Through the official SDK stdio client.
    async def scenario() -> list[str]:
        params = StdioServerParameters(command=sys.executable, args=["-I", "-m", "rota_mcp"], cwd=str(cwd), env=env)
        async with Client(params) as client:
            return [t.name for t in (await client.list_tools()).tools]

    assert anyio.run(scenario) == list(CORE_TOOL_NAMES)
