# Ellipix on your own computer

Ellipix runs as a small program on your computer and opens in your browser. Your data stays in a folder
on this computer.

## Install (Windows, macOS, Linux)

1. Install **uv** (it also brings the right Python):
   - Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
   - macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Install Ellipix: `uv tool install "ellipix"`
3. Start: `ellipix start` - your browser opens the desk.

## Every day

| Command | What it does |
|---|---|
| `ellipix start` | starts Ellipix and opens the browser |
| `ellipix open` | opens the browser again |
| `ellipix stop` | stops Ellipix |
| `ellipix doctor` | checks that everything is fine |
| `ellipix backup` (`yedek`) | saves a dated copy of your data (a .ellipix file in the `yedekler` folder) |
| `ellipix restore FILE` (`geri-yukle`) | puts a backup back; close Ellipix first, your current data is moved aside, not deleted |
| `ellipix folder` | picks your work folder; files are read on this computer only |
| `ellipix autostart on` | starts Ellipix when you log in |

Data folder: Windows `%LOCALAPPDATA%\Ellipix\veri`, macOS `~/Library/Application Support/Ellipix/veri`,
Linux `~/.local/share/ellipix/veri`. Another folder: `ellipix --data <folder> start` (remembered).

## Kurulum (Türkçe)

1. **uv**'yi kurun (doğru Python'u da getirir): Windows'ta PowerShell'e yukarıdaki ilk komutu, Mac/Linux'ta
   terminale ikinci komutu yapıştırın.
2. `uv tool install "ellipix"` yazın.
3. `ellipix start` yazın; tarayıcınızda masa açılır. Verileriniz bu bilgisayarda kalır.
