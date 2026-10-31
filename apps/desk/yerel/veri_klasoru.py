"""Settings > Your data (local install only): where the data lives, show it, move the desk to another folder.

POST /api/v2/veri-klasoru {islem: "bilgi"}            -> {klasor}
                          {islem: "ac"}               -> shows the folder in the file manager
                          {islem: "gozat"}            -> {klasor: chosen | None} (native folder picker on this computer)
                          {islem: "denetle", klasor}  -> {klasor, durum: "bos" | "alan", esitleme}; nothing written
  esitleme: "onedrive" | "google_drive" | "dropbox" | "icloud" | null (#338: the screen explains it once)
                          {islem: "degistir", klasor} -> starts the desk there, remembers it, {url}; this one stops
POST /api/v2/kendi-alan  (the sample desk)            -> {url} of the person's own desk; the sample desk then stops
A refused folder answers {ok: false, sorun: <code>}; the screen words it. The old folder is never moved or deleted.

The picker runs here, in the desk process, not in the app window: the desk page is a remote origin with no Tauri IPC
(src-tauri/capabilities/default.json), and the embedded Python has no Tk, so Windows gets its own dialog via PowerShell.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any

from rota_shared import ortam

from yerel import esitleme, os_adapters, runtime, workspace

NO_WINDOW = 0x0800_0000 if sys.platform == "win32" else 0  # no console window (the dialog itself still shows)
PROGRAM = runtime.DESK.parents[1]  # the package folder (the updater swaps it) or the repository
# The current Windows folder picker (IFileOpenDialog, the one Explorer uses), owned by the Ellipix window in front (the
# one the person just clicked), so it opens on top of the app. Windows PowerShell's FolderBrowserDialog was the old
# tree dialog and opened behind the app (owner, 23 Eki).
PICK_CS = """
using System; using System.Runtime.InteropServices;
public static class RotaKlasor {
  [ComImport, Guid("DC1C5A9C-E88A-4dde-A5A1-60F82A20AEF7")] class Dialog {}
  [ComImport, Guid("42f85136-db7e-439c-85f1-e4075d135fc8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IFileDialog {
    [PreserveSig] int Show(IntPtr parent);
    void SetFileTypes(uint c, IntPtr t); void SetFileTypeIndex(uint i); void GetFileTypeIndex(out uint i);
    void Advise(IntPtr e, out uint c); void Unadvise(uint c);
    void SetOptions(uint fos); void GetOptions(out uint fos);
    void SetDefaultFolder(IShellItem si); void SetFolder(IShellItem si);
    void GetFolder(out IShellItem si); void GetCurrentSelection(out IShellItem si);
    void SetFileName([MarshalAs(UnmanagedType.LPWStr)] string n);
    void GetFileName([MarshalAs(UnmanagedType.LPWStr)] out string n);
    void SetTitle([MarshalAs(UnmanagedType.LPWStr)] string t);
    void SetOkButtonLabel([MarshalAs(UnmanagedType.LPWStr)] string t);
    void SetFileNameLabel([MarshalAs(UnmanagedType.LPWStr)] string t);
    void GetResult(out IShellItem si);
  }
  [ComImport, Guid("43826D1E-E718-42EE-BC55-A1E261C37BFE"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IShellItem {
    void BindToHandler(IntPtr pbc, ref Guid bhid, ref Guid riid, out IntPtr ppv);
    void GetParent(out IShellItem si);
    void GetDisplayName(uint sigdn, [MarshalAs(UnmanagedType.LPWStr)] out string name);
  }
  [DllImport("shell32.dll", CharSet = CharSet.Unicode, PreserveSig = false)]
  static extern void SHCreateItemFromParsingName(string path, IntPtr pbc, ref Guid riid, out IShellItem item);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, System.Text.StringBuilder s, int n);
  // a dialog disables its owner until it closes: only Ellipix may be the owner, never another program in front
  static IntPtr Owner() {
    IntPtr h = GetForegroundWindow();
    var s = new System.Text.StringBuilder(256);
    GetWindowText(h, s, 256);
    return s.ToString().Contains("Ellipix") ? h : IntPtr.Zero;
  }
  public static string Pick(string start) {
    IFileDialog d = (IFileDialog)new Dialog();
    uint o; d.GetOptions(out o); d.SetOptions(o | 0x20 | 0x40 | 0x800);
    d.SetTitle("Ellipix");
    if (!string.IsNullOrEmpty(start) && System.IO.Directory.Exists(start)) {
      try {
        Guid g = typeof(IShellItem).GUID; IShellItem si;
        SHCreateItemFromParsingName(start, IntPtr.Zero, ref g, out si); d.SetFolder(si);
      } catch (Exception) { }
    }
    if (d.Show(Owner()) != 0) return null;
    IShellItem r; d.GetResult(out r); string path; r.GetDisplayName(0x80058000, out path); return path;
  }
}
"""  # noqa: E501 (C# source text)
PICK_PS = (
    "Add-Type -TypeDefinition $env:ROTA_CS;"
    "$p=[RotaKlasor]::Pick($env:ROTA_YOL);"
    "if($p){[Console]::OutputEncoding=[Text.Encoding]::UTF8;[Console]::Out.Write($p)}"
)


def system_dirs() -> list[Path]:
    """Folders a workspace must never go into (or be): the operating system's and the installed programs'."""
    if sys.platform == "win32":
        names = ("SystemRoot", "windir", "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "ProgramData")
        dirs = [os.environ.get(n) for n in names]
    else:
        dirs = ["/bin", "/boot", "/dev", "/etc", "/lib", "/lib64", "/proc", "/sbin", "/sys", "/usr", "/var", "/opt"]
        dirs += ["/System", "/Library", "/Applications", "/private"] if sys.platform == "darwin" else []
    return [Path(d).resolve() for d in dirs if d] + [PROGRAM.resolve()]


def _inside(p: Path, root: Path) -> bool:
    return p == root or root in p.parents


def _state_of(p: Path) -> str | None:
    """'alan' = an Ellipix workspace, 'bos' = empty or not there yet, None = holds other files."""
    if (p / "KOPYA.json").is_file():
        return "alan"
    return "bos" if not p.exists() or (p.is_dir() and not any(p.iterdir())) else None


def check(raw: str, current: Path) -> tuple[Path, str]:
    """The folder the desk would move to and its state; ValueError(code) when it must not be used."""
    s = str(raw or "").strip().strip('"')
    if not s:
        raise ValueError("bos_yol")
    p = Path(os.path.expanduser(s))
    if not p.is_absolute():
        raise ValueError("tam_yol")
    p = p.resolve()
    if p == Path(p.anchor) or p == Path.home().resolve() or any(_inside(p, d) for d in system_dirs()):
        raise ValueError("sistem")
    cur = current.resolve()
    if p == cur:
        raise ValueError("ayni")
    if _inside(p, cur) or _inside(p, runtime.sample_dir().resolve()):
        raise ValueError("ic_ice")
    if p.exists() and not p.is_dir():
        raise ValueError("dosya")
    state = _state_of(p)
    if state is None:  # e.g. Documents: the workspace goes into its own subfolder there, nothing else is touched
        p = p / "Ellipix"
        state = _state_of(p)
        if state is None:
            raise ValueError("dolu")
    probe = p if p.is_dir() else p.parent
    if not probe.is_dir():
        raise ValueError("yok")
    try:
        with tempfile.TemporaryFile(dir=probe):
            pass
    except OSError as e:
        raise ValueError("yazilamaz") from e
    return p, state


def pick(initial: str = "") -> str | None:
    if sys.platform != "win32":
        return workspace.choose_folder(initial or None)
    # fixed script from PATH's Windows PowerShell; the start folder goes in through the environment, never the code
    r = subprocess.run(  # noqa: S603
        ["powershell", "-NoProfile", "-STA", "-Command", PICK_PS],  # noqa: S607
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900,
        creationflags=NO_WINDOW, env=ortam.temiz({"ROTA_YOL": initial, "ROTA_CS": PICK_CS}), check=False,
    )  # fmt: skip
    return r.stdout.strip() or None


def open_desk(data: Path, mcp: bool = False, sample: bool = False) -> str:
    """Start (or find) the desk on `data`; a one-time ticket signs the person in there (as packaging/desktop does)."""
    kapi = str(runtime._state(runtime.data_dir()).get("kapi") or "")  # noqa: SLF001 - opened by the app: closes with it
    info = runtime.start(data, mcp=mcp, sample=sample, kapi=kapi)
    return runtime.signed_in_url(data, info, mcp=mcp, sample=sample, kapi=kapi)


def stop_soon(data: Path, bridge_to: Path | None = None) -> None:
    """This desk hands over: its MCP server and then itself stop a moment after the answer has gone out.
    ``bridge_to``: the agent bridge then starts beside the new desk (before this process ends, so it really does)."""

    def bye() -> None:
        st = runtime._state(data)  # noqa: SLF001 - the runtime's own state file
        if st.get("mcp_pid"):
            try:
                os.kill(int(st["mcp_pid"]), signal.SIGTERM)
            except OSError:
                pass
        (data / runtime.STATE_FILE).unlink(missing_ok=True)
        if bridge_to:
            try:
                runtime.start(bridge_to)  # the desk there is up: this only adds its MCP server (own session)
            except (OSError, RuntimeError, SystemExit):
                pass
        os._exit(0)

    threading.Timer(1.5, bye).start()


def handle(req: dict[str, Any], data: Path) -> tuple[int, dict[str, Any]]:
    step = str(req.get("islem", "bilgi"))
    try:
        if step == "bilgi":
            root = runtime.projects_root(data)
            return 200, {"ok": True, "klasor": str(data), "esitleme": esitleme.provider(data),
                         "projects_root": str(root) if root else ""}  # fmt: skip
        if step == "projects_root":  # Settings: where NEW projects get their folder; old ones stay where they are
            root = Path(os.path.expanduser(str(req.get("klasor", "")).strip().strip('"')))
            if not root.is_absolute() or root == Path(root.anchor):
                return 200, {"ok": False, "sorun": "tam_yol"}
            root.mkdir(parents=True, exist_ok=True)
            runtime.save_config(projects_root=str(root.resolve()))
            return 200, {"ok": True, "projects_root": str(root.resolve())}
        if step == "ac":
            return 200, {"ok": os_adapters.reveal(data / "KOPYA.json")}
        if step == "gozat":
            return 200, {"ok": True, "klasor": pick(str(req.get("baslangic") or data.parent))}
        if step in ("denetle", "degistir"):
            new, state = check(str(req.get("klasor", "")), data)
            if step == "denetle":
                return 200, {"ok": True, "klasor": str(new), "durum": state, "esitleme": esitleme.provider(new)}
            had_mcp = bool(runtime._state(data).get("mcp_pid"))  # noqa: SLF001
            url = open_desk(new, mcp=False)
            runtime.save_config(data_dir=str(new))  # after the new desk is up: a failed start changes nothing
            stop_soon(data, new if had_mcp else None)  # the agent bridge follows once the old one let go of its port
            return 200, {"ok": True, "klasor": str(new), "url": url, "esitleme": esitleme.provider(new)}
    except ValueError as e:
        return 200, {"ok": False, "sorun": str(e)}
    except (OSError, RuntimeError, SystemExit, subprocess.TimeoutExpired) as e:
        return 500, {"ok": False, "hata": str(e)[:300]}
    return 400, {"ok": False, "hata": "islem"}


def own_workspace() -> tuple[int, dict[str, Any]]:
    """From the sample desk: open the person's own workspace and close the sample."""
    try:
        url = open_desk(runtime.data_dir())
    except (OSError, RuntimeError, SystemExit) as e:
        return 500, {"ok": False, "hata": str(e)[:300]}
    stop_soon(runtime.sample_dir())
    return 200, {"ok": True, "url": url}


def is_local_sample(data: str) -> bool:
    return Path(data).resolve() == runtime.sample_dir().resolve()
