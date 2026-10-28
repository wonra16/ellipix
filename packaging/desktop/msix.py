"""Microsoft Store package (.msix) from the Tauri build. Tauri 2 makes NSIS/MSI only; the Store signs an MSIX itself,
so this one is left unsigned on purpose (an MSI/EXE submission would need our own code-signing certificate).

    python packaging/desktop/msix.py --name <Package/Identity/Name> --publisher "<Package/Identity/Publisher>"
                                     --publisher-name "<PublisherDisplayName>" [--version 0.1.0.0]

The three values come from Partner Center > the reserved app > Product identity (README.md). Without them the
placeholders below are written, which makeappx accepts but the Store refuses. Needs the Windows SDK (makeappx.exe)
and a finished `npx tauri build` (the exe) plus build/portable/Ellipix (the bundled desk).
"""

from __future__ import annotations

import argparse
import glob
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import quoteattr

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
EXE = HERE / "src-tauri" / "target" / "release" / "Ellipix.exe"
ICONS = HERE / "src-tauri" / "icons"
LOGOS = ("StoreLogo.png", "Square44x44Logo.png", "Square150x150Logo.png")

MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
  xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
  xmlns:desktop="http://schemas.microsoft.com/appx/manifest/desktop/windows10"
  xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
  IgnorableNamespaces="uap desktop rescap">
  <Identity Name={name} Publisher={publisher} Version={version} ProcessorArchitecture="x64"/>
  <Properties>
    <DisplayName>Ellipix</DisplayName>
    <PublisherDisplayName>{publisher_name}</PublisherDisplayName>
    <Logo>Assets\\StoreLogo.png</Logo>
  </Properties>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.19041.0" MaxVersionTested="10.0.26100.0"/>
  </Dependencies>
  <Resources><Resource Language="tr-tr"/><Resource Language="en-us"/></Resources>
  <Applications>
    <Application Id="Ellipix" Executable="Ellipix.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="Ellipix" Description="\u0130\u015fin, ajanlar\u0131n ve kararlar\u0131n \
tek masada."
        BackgroundColor="transparent" Square150x150Logo="Assets\\Square150x150Logo.png"
        Square44x44Logo="Assets\\Square44x44Logo.png">
      </uap:VisualElements>
    </Application>
  </Applications>
  <Capabilities><rescap:Capability Name="runFullTrust"/></Capabilities>
</Package>
"""


def makeappx() -> str:
    found = sorted(glob.glob(r"C:\Program Files (x86)\Windows Kits\10\bin\10.*\x64\makeappx.exe"))
    if not found:
        raise SystemExit("makeappx.exe not found: install the Windows SDK (VS Build Tools > Windows 11 SDK)")
    return found[-1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default="00000Ellipix.Ellipix", help="Package/Identity/Name (placeholder)")
    ap.add_argument(
        "--publisher",
        default="CN=00000000-0000-0000-0000-000000000000",
        help="Package/Identity/Publisher (placeholder)",
    )
    ap.add_argument("--publisher-name", default="Ellipix", help="PublisherDisplayName")
    ap.add_argument("--version", default="0.1.0.0", help="four parts; the Store wants the last one 0")
    a = ap.parse_args()
    if not EXE.is_file():
        raise SystemExit(f"{EXE} missing: run `npx tauri build` first")
    layout = REPO / "build" / "desktop" / "msix"
    if layout.exists():
        shutil.rmtree(layout)  # our own build output
    shutil.copytree(REPO / "build" / "portable" / "Ellipix", layout / "Ellipix")
    shutil.copy2(EXE, layout / "Ellipix.exe")
    (layout / "Assets").mkdir()
    for logo in LOGOS:
        shutil.copy2(ICONS / logo, layout / "Assets" / logo)
    xml = MANIFEST.format(name=quoteattr(a.name), publisher=quoteattr(a.publisher), version=quoteattr(a.version),
                          publisher_name=a.publisher_name.replace("&", "&amp;").replace("<", "&lt;"))  # fmt: skip
    (layout / "AppxManifest.xml").write_text(xml, encoding="utf-8")
    out = REPO / "build" / "desktop" / f"Ellipix_{a.version}_x64.msix"
    subprocess.run([makeappx(), "pack", "/o", "/d", str(layout), "/p", str(out)], check=True, capture_output=True)  # noqa: S603
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB (unsigned: Partner Center signs it)")  # noqa: T201
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
