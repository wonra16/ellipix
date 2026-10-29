# Ellipix desktop app (prototype, Tauri 2)

The same local desk (`apps/desk`) in its own window: own icon, no browser tab, no console. The window shows a short
splash, the first run shows the component chooser (technical parts only: the desk, the agent bridge, start at login),
then the desk loads from `127.0.0.1:<free port>`. Quitting the app stops the desk it started.

Everything else is chosen inside the desk, where it means something (#295): after the intro, "Look at the sample first" (the
separate sample desk) or "Set up my own space" (what you work on, work folder, Radar sources, then **Connect your agent**:
the agent apps found on this computer, exactly what will be written, connect after a yes, undo any time, optional
bundled skills with our check badge). The same box lives in Settings › Setup › Connections. Radar › Sources has
"who does which scan"; turning on a scan that reads with your own session explains the Chrome extension first.
Browser and web-beta users: the local-only parts answer "off" there and draw nothing.

| File | What it does |
|---|---|
| `bilesenler.json` | the parts the app sets up: name, plain-Turkish purpose, required or not; `dogrula.py` fills size and checks |
| `dogrula.py` | runs the checks for real (licence, source vs repo + pinned sha256, version + sha256, pip-audit / npm audit / scans, smoke test) |
| `masaustu.py` | the helper the window runs with the bundled Python: open the desk, save choices, set up only what is ticked, stop |
| `ui/` | splash + chooser (desk tokens, the desk's own `fonts.css` and `karakter.js` mascot) |
| `src-tauri/` | the window (Rust), NSIS config, per-user install hooks, icons (the Ellipix app icon from the brand kit, `icons/kaynak.svg`; `npx tauri icon` on its 1024 px render) |
| `msix.py` | Microsoft Store package from the build (unsigned: the Store signs it) |
| `linux/` | key and signing scripts for the Linux packages (owner's own GPG key) |

## Build (Windows)

```
python packaging/windows/portable.py            # embedded Python + Node + desk -> build/portable/Ellipix
python packaging/desktop/dogrula.py             # fills bilesenler.json; commit it with the release
python packaging/desktop/hazirla.py             # stages ui + helper
cd packaging/desktop && npm ci --include=dev && npx tauri build   # needs Rust (rustup, stable MSVC) + VS Build Tools C++
python packaging/desktop/msix.py --name ... --publisher "CN=..." --publisher-name ...   # Store package
```

Output: `src-tauri/target/release/bundle/nsis/Ellipix_<v>_x64-setup.exe` (per-user, no admin, installs to
`%LOCALAPPDATA%\Programs\Ellipix`, Start menu entry, uninstaller). Data stays in `%LOCALAPPDATA%\Ellipix` and is never
removed by the uninstaller.

The installer is one click: no folder page, no Start menu page, a short progress screen, then the app opens and its
own chooser takes over. That is `src-tauri/windows/installer.nsi`, Tauri 2.12.1's NSIS template with three changes
marked `Ellipix:`. When the Tauri CLI version changes, take the new template from the bundler and re-apply them.

## Signing and the SmartScreen warning

The NSIS installer is unsigned: on download Windows SmartScreen shows "Windows protected your PC" and the person must
click "More info > Run anyway". Signing it would need a code-signing certificate (paid); the owner's decision (#292) is
to sign through the Microsoft Store instead. Store installs carry no warning.

## Microsoft Store: what the owner does in Partner Center

The Store signs **MSIX** packages itself. An EXE/MSI submission is NOT re-signed: Microsoft requires that installer to
be signed with our own certificate from a trusted CA, so with no certificate the route is MSIX (`msix.py`).

1. Open a free individual developer account: https://partner.microsoft.com/dashboard/registration (Microsoft account, ID check).
2. Apps and games > New product > **MSIX or PWA app** > reserve the name **Ellipix**.
3. The product's **Product identity** page shows three values. Send them to Usta (they are not secrets):
   - `Package/Identity/Name` (like `12345Ellipix.Ellipix`)
   - `Package/Identity/Publisher` (like `CN=1A2B3C4D-...`)
   - `Package/Properties/PublisherDisplayName`
4. Usta builds: `python packaging/desktop/msix.py --name <1> --publisher "<2>" --publisher-name "<3>" --version 0.1.0.0`.
5. Start a submission: Pricing (free), Properties (Productivity), Age rating questionnaire, Store listing (Turkish +
   English text, at least one 1366x768 screenshot: `paylasim/2026-10-22-tasarim/masaustu/`), privacy policy URL
   (required: the app runs a local server and an agent bridge).
6. Packages: upload `build/desktop/Ellipix_0.1.0.0_x64.msix`. The **runFullTrust** capability needs a short
   justification: "Desktop app that runs its own local server (bundled Python) on 127.0.0.1."
7. Submit. Certification usually takes 1 to 3 working days.

Known MSIX differences to fix before the first submission: inside MSIX, writes to `%LOCALAPPDATA%` are redirected
to the package's private folder (data is removed when the Store app is uninstalled, and is not shared with the
portable package); "start at login" must use the MSIX `windows.startupTask` extension instead of the Startup folder.

## Linux

`tauri.linux.conf.json` builds AppImage, deb and rpm. Linux has no embedded Python: the system `python3` (>= 3.11)
runs the desk (stdlib only); the agent bridge is not in the Linux package yet. Build inside WSL/Ubuntu after
`hazirla.py --linux`. Signing with the owner's own GPG key:

1. On your own machine (Linux or WSL), once: `bash packaging/desktop/linux/anahtar-olustur.sh "Ellipix Package Signature <email>"`.
   gpg asks for a passphrase twice in its own window. Choose a long one, write it down offline. Nobody else sees it.
2. Commit only `packaging/desktop/linux/ellipix-paket.pub.asc` (the public key). Never commit `~/.gnupg`.
3. Back up the private key offline: `gpg --export-secret-keys --armor <fingerprint> > ellipix-gizli.asc` to a USB stick, then delete that file from the disk.
4. For each release: `bash packaging/desktop/linux/imzala.sh <folder with packages>`; gpg asks the passphrase;
   upload the packages with `SHA256SUMS`, `SHA256SUMS.asc` and the `.sig` files.
