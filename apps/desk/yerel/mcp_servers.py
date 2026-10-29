"""Connections > Agents > MCP servers (owner 29 Oct: "I could not see the MCPs"): which MCP servers the person's own
agent apps already use, read from their config files on this computer. Read only, own install only, the person only
(not on the agent allowlist, ADR 0003).

Only three things leave this module per server: its name, its kind ("command": a program it starts, "url": an address
it calls) and which agent app has it (and where: global, a project folder's name, a plugin). Never a value from
env, headers or args, never the command line or the address itself: those are where keys live.

Where each app keeps them: packages/deneyim/clients.json ("mcp": paths under the home folder and the key), plus
Claude Code's per-project lists in ~/.claude.json and its installed plugins' .mcp.json files, Claude Desktop's
claude_desktop_config.json and OpenCode's opencode.jsonc.
"""

from __future__ import annotations

import json
import os
import re
import tomllib
from pathlib import Path
from typing import Any

ROUTE = "/api/v2/agents/mcp-servers"
PACK = Path(__file__).resolve().parents[3] / "packages" / "deneyim"
URL_TYPES = {"http", "sse", "remote", "streamable-http", "streamablehttp", "ws"}
NAME = re.compile(r"[^\w .@:/+-]")


def _read(path: Path) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return {}
    try:
        if path.suffix == ".toml":
            return tomllib.loads(text)
        if path.suffix == ".jsonc":  # comments and trailing commas (OpenCode); a // inside a string is kept
            text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", text, flags=re.S)
            text = re.sub(r",(\s*[}\]])", r"\1", text)
        out = json.loads(text)
    except (ValueError, tomllib.TOMLDecodeError):
        return {}
    return out if isinstance(out, dict) else {}


def kind(entry: Any) -> str:
    """'url' for a server it calls at an address, 'command' for one it starts, '' when it cannot tell."""
    if not isinstance(entry, dict):
        return ""
    t = str(entry.get("type") or entry.get("transport") or "").lower()
    if entry.get("url") or entry.get("serverUrl") or entry.get("httpUrl") or t in URL_TYPES:
        return "url"
    return "command" if entry.get("command") or t in ("stdio", "local") else ""


def _rows(servers: Any, agent: str, where: str) -> list[dict[str, str]]:
    if not isinstance(servers, dict):
        return []
    out = []
    for name, entry in servers.items():
        if isinstance(entry, dict) and entry.get("enabled") is False:  # OpenCode / Codex: turned off there
            continue
        out.append({"name": NAME.sub("", str(name))[:80], "kind": kind(entry), "agent": agent, "where": where})
    return out


def homes() -> tuple[Path, Path | None]:
    """The home folder and Windows' roaming folder; ELLIPIX_HOME (tests, a sandbox) stands for both."""
    if os.environ.get("ELLIPIX_HOME"):
        home = Path(os.environ["ELLIPIX_HOME"])
        return home, home / "AppData" / "Roaming"
    return Path.home(), Path(os.environ["APPDATA"]) if os.environ.get("APPDATA") else None


def listing(home: Path, appdata: Path | None = None) -> list[dict[str, str]]:
    """Every MCP server the agent apps on this computer list, as {name, kind, agent, where}."""
    clients = json.loads((PACK / "clients.json").read_text(encoding="utf-8"))["clients"]
    out: list[dict[str, str]] = []
    for cid, c in clients.items():
        mcp, who = c.get("mcp") or {}, c.get("connect") or cid  # who: the agent's id on Connections
        for rel in mcp.get("paths") or []:
            f = home / rel
            if f.suffix not in (".json", ".toml") or not f.is_file():
                continue
            data = _read(f)
            out += _rows(data.get(mcp.get("key")), who, "")
            if cid == "claude-code":  # per-project lists in the same file: the folder's name only
                for proj, v in (data.get("projects") or {}).items():
                    out += _rows((v or {}).get("mcpServers"), who, Path(str(proj)).name)
        if cid == "opencode":
            out += _rows(_read(home / ".config" / "opencode" / "opencode.jsonc").get("mcp"), who, "")
    plugins = _read(home / ".claude" / "plugins" / "installed_plugins.json").get("plugins") or {}
    for pid, installs in plugins.items() if isinstance(plugins, dict) else []:
        for inst in installs if isinstance(installs, list) else [installs]:
            base = Path(str((inst or {}).get("installPath") or "")) if isinstance(inst, dict) else None
            if base and str(base) != "." and (base / ".mcp.json").is_file():
                data = _read(base / ".mcp.json")
                out += _rows(data.get("mcpServers", data), "claude", "plugin " + str(pid).split("@")[0])
    for desk in (appdata / "Claude" if appdata else None, home / "Library" / "Application Support" / "Claude"):
        if desk and (desk / "claude_desktop_config.json").is_file():
            out += _rows(_read(desk / "claude_desktop_config.json").get("mcpServers"), "claude-desktop", "")
            break
    seen, uniq = set(), []
    for r in out:
        k = (r["agent"], r["where"], r["name"])
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    return uniq


def _short(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower().removesuffix("-mcp").removesuffix("mcp").removesuffix("-server"))


def with_catalog(rows: list[dict[str, str]], cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each row with the Ellipix catalog card of the same name, when there is one (its id and name)."""
    by = {}
    for k in cards:
        if k.get("kind") == "mcp" or "mcp" in str(k.get("kind") or ""):
            for n in (k.get("id"), k.get("name")):
                if n and _short(str(n)):
                    by.setdefault(_short(str(n)), k)
    out = []
    for r in rows:
        k = by.get(_short(r["name"]))
        out.append({**r, **({"catalog_id": k.get("id"), "catalog_name": k.get("name")} if k else {})})
    return out
