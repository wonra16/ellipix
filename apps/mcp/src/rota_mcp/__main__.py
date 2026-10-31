"""Entry point: `python -I -m rota_mcp` (stdio) or `python -m rota_mcp --http 127.0.0.1:7796`.

stdout carries JSON-RPC only; anything human-readable goes to stderr (ONARIM OK-001).
"""

from __future__ import annotations

import argparse
import hmac
import json
import os
import sys
from pathlib import Path
from typing import Any

import anyio
from mcp.server.stdio import stdio_server

from rota_mcp.server import build_server, note_client


async def _run_stdio() -> None:
    server = build_server()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="rota-mcp")
    parser.add_argument("--http", metavar="HOST:PORT", help="serve Streamable HTTP instead of stdio")
    args = parser.parse_args(argv)
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(encoding="utf-8")
    if not args.http:
        anyio.run(_run_stdio)
        return
    import uvicorn

    host, _, port = args.http.partition(":")
    app = build_server().streamable_http_app(stateless_http=True, json_response=True, host=host or "127.0.0.1")
    key = os.environ.get("ROTA_HTTP_TOKEN", "")
    keys = os.environ.get("ROTA_ANAHTARLAR", "")  # Tur 2a: <platform home>/anahtarlar, one key per connection
    guard = keyed(app, key, Path(keys) if keys else None) if key else app
    uvicorn.run(named(guard), host=host or "127.0.0.1", port=int(port or 7796), log_level="warning")


# Tur 1 (audit 1c): the desktop install starts this server with the local agent key; a caller without
# "Authorization: Bearer <key>" gets a plain 401 that says how to repair the connection, and never reaches a tool.
REFUSED = json.dumps(
    {
        "jsonrpc": "2.0",
        "id": None,
        "error": {
            "code": -32001,
            "message": "Ellipix needs its local key for this connection. In Ellipix open Settings > Agents and press "
            "Repair next to this agent (Turkish: Ayarlar > Ajanlar > Onar).",
        },
    }
).encode()


CONNECTION_HEADER = b"x-rota-baglanti"  # set here only: which connection called (the desk's actor id)


def connection_of(given: str, keys_dir: Path | None) -> str:
    """The connection whose key file holds ``given`` (Tur 2a, e.5), or ''. Read at every call: a key "Undo" moved to
    the archive is refused from the next call on."""
    if not keys_dir or len(given) < 32:
        return ""
    try:
        files = [f for f in keys_dir.iterdir() if f.is_file() and f.name.startswith("bag_")]
    except OSError:
        return ""
    for f in files:
        try:
            if hmac.compare_digest(f.read_text(encoding="utf-8").strip().encode(), given.encode()):
                return f.name
        except OSError:
            continue
    return ""


def named(app: Any) -> Any:
    """Passes every request on untouched and shows its body to note_client (Y19: the name given at initialize)."""

    async def seen(scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await app(scope, receive, send)
            return
        ua = dict(scope.get("headers") or []).get(b"user-agent", b"").decode("latin-1")
        body = bytearray()

        async def listen() -> Any:
            m = await receive()
            if m.get("type") == "http.request" and len(body) < 65536:
                body.extend(m.get("body") or b"")
                if not m.get("more_body"):
                    note_client(bytes(body), ua)
            return m

        await app(scope, listen, send)

    return seen


def keyed(app: Any, key: str, keys_dir: Path | None = None) -> Any:
    async def guard(scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") == "http":
            headers_in = [(k, v) for k, v in scope.get("headers") or [] if k.lower() != CONNECTION_HEADER]
            auth = dict(headers_in).get(b"authorization", b"").decode("latin-1")
            given = auth[7:].strip() if auth[:7].lower() == "bearer " else ""
            who = connection_of(given, keys_dir)
            if not who and not hmac.compare_digest(given.encode(), key.encode()):
                headers = [(b"content-type", b"application/json"), (b"content-length", str(len(REFUSED)).encode())]
                await send({"type": "http.response.start", "status": 401, "headers": headers})
                await send({"type": "http.response.body", "body": REFUSED})
                return
            scope = {**scope, "headers": headers_in + ([(CONNECTION_HEADER, who.encode())] if who else [])}
        await app(scope, receive, send)

    return guard


if __name__ == "__main__":
    main()
