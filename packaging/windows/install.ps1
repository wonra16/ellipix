# Ellipix one-step install for Windows (no admin rights). Run in PowerShell:
#   powershell -ExecutionPolicy ByPass -File install.ps1
# Installs uv (which brings Python) if missing, then Ellipix, then starts it.
$ErrorActionPreference = "Stop"
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv..."
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    $env:PATH = "$env:USERPROFILE\.local\bin;$env:PATH"
}
$source = if ($env:ELLIPIX_SOURCE) { $env:ELLIPIX_SOURCE } elseif ($env:ROTAHQ_SOURCE) { $env:ROTAHQ_SOURCE } else { "ellipix" }
uv tool install --force $source
uv tool update-shell
& "$env:USERPROFILE\.local\bin\ellipix.exe" start
