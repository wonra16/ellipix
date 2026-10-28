#!/bin/sh
# Ellipix one-step install for macOS and Linux (no root). Run: sh install.sh
# Installs uv (which brings Python) if missing, then Ellipix, then starts it.
set -eu
if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  PATH="$HOME/.local/bin:$PATH"
fi
uv tool install --force "${ELLIPIX_SOURCE:-${ROTAHQ_SOURCE:-ellipix}}"
uv tool update-shell || true
"$HOME/.local/bin/ellipix" start
