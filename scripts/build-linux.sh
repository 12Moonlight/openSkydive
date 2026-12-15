#!/usr/bin/env bash
# Builds openSkydive for Linux: a .deb package and an AppImage.
# Usage: scripts/build-linux.sh [--install]
#   --install  also installs the .deb with apt (asks for your password)
# Needs Rust, Node.js and the packages in scripts/linux-packages.txt.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="$HOME/.cargo/bin:$HOME/.local/opt/node/bin:$HOME/.local/bin:$PATH"
cd "$ROOT"

need() {
  echo "Building openSkydive needs $1. $2" >&2
  exit 1
}
[ "$(uname)" = "Linux" ] || need "Linux" "Use scripts/build-dmg.sh on a Mac and scripts\\build-exe.ps1 on Windows."
command -v cargo >/dev/null || need "Rust" "Install it from https://rustup.rs"
command -v npm >/dev/null || need "Node.js" "Install it from https://nodejs.org"
pkg-config --exists webkit2gtk-4.1 dbus-1 2>/dev/null ||
  need "the Linux build packages" "On Debian or Ubuntu: sudo apt install \$(cat scripts/linux-packages.txt)"

install=0
for arg in "$@"; do
  case "$arg" in
    --install) install=1 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

[ -d node_modules ] || npm ci
npx tauri build --bundles deb,appimage

out="src-tauri/target/release/bundle"
deb="$(ls -t "$out"/deb/*.deb | head -n 1)"
appimage="$(ls -t "$out"/appimage/*.AppImage | head -n 1)"
echo
echo "Package:  $ROOT/$deb"
echo "AppImage: $ROOT/$appimage"

if [ "$install" = 1 ]; then
  sudo apt install -y "$ROOT/$deb"
  echo "Installed. Start openSkydive from your app menu."
fi
