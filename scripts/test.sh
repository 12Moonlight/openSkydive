#!/usr/bin/env bash
# Runs every test suite: overlay (TypeScript), core (Rust), bridge (Python).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="$HOME/.cargo/bin:$HOME/.local/opt/node/bin:$HOME/.local/bin:$PATH"
cd "$ROOT" && npx tsc --noEmit && npx vitest run
cd "$ROOT/src-tauri" && cargo test --lib --test mcp_mode --quiet && cargo clippy --quiet -- -D warnings
cd "$ROOT/bridge" && .venv/bin/python -m pytest -q
