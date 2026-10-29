"""K8: Ellipix's skill pack in the person's agent app, from Connections, only after their click.

    durum(ajan)  -> {durum: kurulu | eski | yok | "", surum, paket, sayi}   (reads files, runs nothing)
    kur(ajan)    -> {ok, kuruldu, atlandi, agents, kept, durum}   (runs packages/deneyim/install.mjs)
    satir(cli)   -> the one card-prompt line when the skills are missing ("" when they are there)

``ajan`` is a Connections id (claude, codex, opencode, cursor, ...) or an agent-session CLI id (claude_code).
install.mjs does the work: skills and the Claude Code sub-agents (``--only skill,agent``), the Claude Code plugin
gate when the claude CLI is there, a receipt in ~/.ellipix, a moved config folder (CLAUDE_CONFIG_DIR, CODEX_HOME,
OPENCODE_CONFIG_DIR) followed for the real home. ELLIPIX_HOME (tests, a sandbox) is passed as --home, where no moved
folder is followed.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from rota_shared import ortam

ROOT = Path(__file__).resolve().parents[3]
PACK = ROOT / "packages" / "deneyim"
INSTALLER = PACK / "install.mjs"
ISTEMCILER: dict[str, dict[str, Any]] = json.loads((PACK / "clients.json").read_text(encoding="utf-8"))["clients"]
MOVED = {"claude-code": "CLAUDE_CONFIG_DIR", "codex": "CODEX_HOME", "opencode": "OPENCODE_CONFIG_DIR"}  # install.mjs
MAIN_SKILL = "ellipix-workspace"  # its rota-version is the pack's version
SURUM = re.compile(r"rota-version:\s*\"([^\"]+)\"")
TAKMA = {"claude_code": "claude-code", **{(v.get("connect") or k): k for k, v in ISTEMCILER.items()}}
NO_WINDOW = 0x0800_0000 if os.name == "nt" else 0
WRITTEN = ("new", "add", "update", "plugin")


def client_of(ajan: str) -> str:
    return TAKMA.get(str(ajan or ""), "")


def _surum(skill_md: Path) -> str:
    try:
        m = SURUM.search(skill_md.read_text(encoding="utf-8"))
    except OSError:
        return ""
    return m[1] if m else ""


def pack_version() -> str:
    return _surum(PACK / "skills" / MAIN_SKILL / "SKILL.md")


def skill_count() -> int:
    return sum(1 for d in (PACK / "skills").iterdir() if (d / "SKILL.md").is_file())


def _home() -> Path:
    return Path(os.environ.get("ELLIPIX_HOME") or Path.home())


def _real_home() -> bool:
    return _home().resolve() == Path.home().resolve()


def _skill_dirs(c: str) -> list[Path]:
    """Where the client reads skills (the same rule as install.mjs skillsRoot), then the folders it also reads."""
    moved = os.environ.get(MOVED.get(c, "-"))
    ilk = Path(moved) / "skills" if moved and _real_home() else _home() / ISTEMCILER[c]["skills"]
    return [ilk, *(_home() / d for d in ISTEMCILER[c].get("also_seen") or [])]


def _receipt(c: str) -> dict[str, Any] | None:
    for kok in (".ellipix", ".rotahq"):  # .rotahq: an install from before the rename
        try:
            return json.loads((_home() / kok / f"receipt-{c}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return None


def durum(ajan: str) -> dict[str, Any]:
    c = client_of(ajan)
    paket = pack_version()
    if not c:
        return {"durum": "", "surum": "", "paket": paket, "sayi": 0}
    out = {"durum": "yok", "surum": "", "paket": paket, "sayi": skill_count(), "istemci": c}
    r = _receipt(c) or {}
    yerler = [Path(e["path"]) for e in r.get("created") or [] if Path(str(e.get("path", ""))).name == MAIN_SKILL]
    if r.get("plugin"):
        yerler.append(Path(r["plugin"].get("market", "")) / "ellipix" / "skills" / MAIN_SKILL)
    yerler += [k / MAIN_SKILL for k in _skill_dirs(c)]
    surum = next((s for s in (_surum(y / "SKILL.md") for y in yerler) if s), "")
    if not surum:
        return out  # no receipt, or one for other parts only (connection, hooks): the skills are not there
    return {**out, "durum": "kurulu" if surum == paket else "eski", "surum": surum}


def satir(cli: str) -> str:
    """K8: the card prompt's one line when the agent app has no Ellipix skills (it still works from the prompt)."""
    d = durum(cli)
    if d["durum"] not in ("yok", "eski"):
        return ""
    ne = "are not installed" if d["durum"] == "yok" else f"are an older version ({d['surum']})"
    return (
        f"Ellipix's skills {ne} in this agent app; work from this prompt alone and do not install anything yourself "
        "(the person can add them from Connections)."
    )


def _node() -> str | None:
    bundled = ROOT / "node" / "node.exe"
    return str(bundled) if bundled.is_file() else shutil.which("node")


def kur(ajan: str, timeout: float = 180) -> dict[str, Any]:
    """Runs install.mjs apply for the skills and sub-agents and returns the receipt the screen shows. Only the person's
    click reaches here (the Connections route is human-only)."""
    c = client_of(ajan)
    node = _node()
    if not c or not node or not INSTALLER.is_file():
        return {"ok": False, "hata": "istemci" if not c else "node", "kuruldu": [], "atlandi": [], "durum": durum(ajan)}
    ev = ["--home", str(_home())] if os.environ.get("ELLIPIX_HOME") else []
    r = subprocess.run(  # noqa: S603 - our own installer, fixed argv
        [node, str(INSTALLER), "apply", "--client", c, "--yes", "--only", "skill,agent", "--json", *ev],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(_home()), timeout=timeout,
        creationflags=NO_WINDOW, check=False, env=ortam.temiz(kendi=True, gecir=MOVED.values()),
    )  # fmt: skip
    try:
        out = json.loads(r.stdout) if r.returncode == 0 else {}
    except ValueError:
        out = {}
    actions = out.get("actions") or []
    if r.returncode or not actions:
        return {"ok": False, "hata": (r.stderr or r.stdout)[-300:], "kuruldu": [], "atlandi": [], "durum": durum(ajan)}
    beceri = [a for a in actions if a.get("kind") == "skill" and not str(a.get("status")).startswith("skip:optional")]
    return {
        "ok": True,
        "kuruldu": [a["id"] for a in beceri if a.get("status") in WRITTEN],
        "atlandi": [
            {"id": a["id"], "neden": str(a.get("status", "")).split(":", 1)[-1]}
            for a in beceri
            if a.get("status") not in WRITTEN
        ],
        "plugin": any(a.get("status") == "plugin" for a in beceri),
        # the sub-agents now on the agent (written now or already the pack's), and old ones an upgrade left in place
        "agents": [
            str(a["id"]).removeprefix("agent-")
            for a in actions
            if a.get("kind") == "agent" and a.get("status") in (*WRITTEN, "skip:same")
        ],
        "kept": [Path(p).name for p in (out.get("upgrade") or {}).get("kept_agents") or []],
        "durum": durum(ajan),
    }
