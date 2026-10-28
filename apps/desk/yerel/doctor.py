"""Doctor (M2): quick health checks of the local install, cached for 10 minutes so the page answers in
<= 200 ms. `fresh=True` re-runs the checks (the "Run doctor" button)."""

from __future__ import annotations

import datetime as dt
import importlib
import json
import shutil
import socket
import sys
import time
from pathlib import Path
from typing import Any

from . import esitleme, os_adapters, runtime, workspace

CACHE_FILE = "doktor-onbellek.json"
TTL_SECONDS = 600
# the parts server.py imports plainly (#423 item 1): if one cannot load, the desk does not start; the doctor names it
REQUIRED = ("hesap.routes", "pano_core.ayarlar", "pano_core.baglantilar", "pano_core.bayrak", "pano_core.drive",
            "pano_core.ilk_deneyim", "pano_core.kart", "pano_core.kisi_karti", "pano_core.radar_proje",
            "pano_core.takvim_google", "pano_core.tuval")  # fmt: skip


def _check(name: str, ok: bool, detail: str) -> dict[str, Any]:
    return {"ad": name, "ok": ok, "detay": detail}


def _lan_ip() -> str:
    """This computer's address on the local network ("" when offline). A UDP connect sends no packet."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))  # TEST-NET-1: never routed
            ip = s.getsockname()[0]
            return "" if ip.startswith("127.") else ip
    except OSError:
        return ""


def loopback_only(ports: list[int]) -> tuple[bool, str]:
    """Our servers must answer on 127.0.0.1 only: a port reachable on the LAN address means a 0.0.0.0 bind (and on
    Windows, a firewall prompt). Ports that are not running are skipped."""
    # shortcut: only the IPv4 LAN address is tried (a "::" bind reachable only over IPv6 is not seen), upgrade with
    # an IPv6 probe when the desk offers IPv6 at all (25 Oct 2026)
    ip = _lan_ip()
    if not ip:
        return True, "no network address to test"
    open_ = []
    for port in ports:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.3)
            if s.connect_ex((ip, port)) == 0:
                open_.append(port)
    return not open_, (f"reachable from the network: {open_}" if open_ else f"127.0.0.1 only ({len(ports)} checked)")


def run_checks(data: Path) -> list[dict[str, Any]]:
    checks = [
        _check("python", sys.version_info >= (3, 11), sys.version.split()[0]),
        _check("data_folder", data.is_dir(), str(data)),
    ]
    try:
        probe = data / ".yazma-denemesi"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        checks.append(_check("data_writable", True, "ok"))
    except OSError as e:
        checks.append(_check("data_writable", False, str(e)))
    free = shutil.disk_usage(data if data.exists() else data.parent).free
    checks.append(_check("disk_space", free > 1_000_000_000, f"{free // 1_000_000} MB free"))
    state = runtime.running(data)
    checks.append(_check("server", bool(state), state["url"] if state else "not running"))
    ports = [int(p) for p in ((state or {}).get("port"), (state or {}).get("mcp_port")) if p]
    checks.append(_check("listen_loopback", *loopback_only(ports)))
    reader = workspace.markitdown_available()
    checks.append(_check("document_reader", reader, "markitdown" if reader else workspace.PLAIN_WARNING))
    gpu = os_adapters.gpu_name()
    checks.append(_check("gpu", True, gpu or "none (not needed)"))
    checks.append(_check("system", True, os_adapters.platform_key()))
    checks.append(_modules())
    # #338: a synced folder is fine (said, not an error); a second computer or conflict copies need the person
    checks.append(_check("synced_folder", True, esitleme.provider(data) or "none"))
    other = esitleme.other_active(data)
    checks.append(_check("second_computer", other is None, f"open on {other['ad']}" if other else "none"))
    copies = esitleme.conflicts(data / "veri")
    checks.append(_check("conflict_copies", not copies, ", ".join(c["kopya"] for c in copies) or "none"))
    return checks


def _modules() -> dict[str, Any]:
    broken = []
    for name in REQUIRED:
        try:
            importlib.import_module(name)
        except Exception as e:  # noqa: BLE001 - any failure to load is what this line reports
            broken.append(f"{name}: {type(e).__name__}")
    return _check("desk_modules", not broken, "; ".join(broken) or f"{len(REQUIRED)} loaded")


def doctor(data: Path, fresh: bool = False) -> dict[str, Any]:
    cache = data / CACHE_FILE
    if not fresh and cache.is_file():
        try:
            cached = json.loads(cache.read_text(encoding="utf-8"))
            if time.time() - float(cached["ts"]) < TTL_SECONDS:
                return {**cached, "cached": True}
        except (OSError, ValueError, KeyError):
            pass
    started = time.perf_counter()
    checks = run_checks(data)
    result = {
        "ts": time.time(),
        "at": dt.datetime.now().isoformat(timespec="seconds"),
        "ms": round((time.perf_counter() - started) * 1000),
        "ok": all(c["ok"] for c in checks if c["ad"] != "server"),
        "checks": checks,
    }
    if data.is_dir():
        cache.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    return {**result, "cached": False}
