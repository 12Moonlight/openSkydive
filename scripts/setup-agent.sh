#!/usr/bin/env bash
# Installs the bridge and the openJiuwen computer-use agent it drives.
# scripts/start.sh runs it when needed; run it by hand only to use another computer-use checkout.
# Usage: scripts/setup-agent.sh [computer-use checkout dir]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CU_DIR="${1:-$HOME/.openskydive/computer-use}"
CU_REPO="https://github.com/openJiuwen-ai/computer-use"

command -v uv >/dev/null || { echo "uv is needed: https://docs.astral.sh/uv/"; exit 1; }

# The Linux driver runs on the system Python, which must load AT-SPI through PyGObject.
if [ "$(uname)" = "Linux" ]; then
  DESKTOP_PYTHON="${COMPUTER_USE_PYTHON:-/usr/bin/python3}"
  "$DESKTOP_PYTHON" -c "import gi; gi.require_version('Atspi', '2.0'); from gi.repository import Atspi" 2>/dev/null || {
    echo "The agent needs AT-SPI for $DESKTOP_PYTHON. On Debian or Ubuntu:"
    echo "  sudo apt install \$(cat scripts/linux-packages.txt)"
    exit 1
  }
fi

if [ ! -d "$CU_DIR/.git" ]; then
  mkdir -p "$(dirname "$CU_DIR")"
  git clone --depth 1 "$CU_REPO" "$CU_DIR"
fi

cd "$ROOT/bridge"
[ -d .venv ] || uv venv --python 3.12
uv pip install --python .venv -e ".[dev,mcp]" -e "$CU_DIR[agent]" opentelemetry-exporter-otlp-proto-common

"$ROOT/scripts/patch-computer-use.sh" "$CU_DIR"

# Builds the native helper (Swift on macOS, C# on Windows, AT-SPI on Linux) that sees and uses apps.
(cd "$CU_DIR" && "$ROOT/bridge/.venv/bin/computer-use-build")

echo "The agent is set up. openSkydive asks for permissions and a key when it starts."
