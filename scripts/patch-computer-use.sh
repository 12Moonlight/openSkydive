#!/usr/bin/env bash
# Patches a computer-use checkout so that its macOS helper compiles with Swift 6.3.
# Usage: scripts/patch-computer-use.sh <computer-use checkout dir>
set -euo pipefail
CU_DIR="$1"

# computer-use 8f79c0b does not compile with Swift 6.3: a private stored property makes the
# struct's memberwise initializer private. Make it internal until upstream fixes it.
POINTER_UNIT="$CU_DIR/os_adapter/macos/Sources/Control/NativeElementPointerUnit.swift"
# The patch uses BSD sed, and only the macOS helper needs it.
if [ "$(uname)" = "Darwin" ] && [ -f "$POINTER_UNIT" ]; then
  sed -i '' 's/^    private var hitRequirement: HitRequirement = .ordinary$/    var hitRequirement: HitRequirement = .ordinary/' "$POINTER_UNIT"
fi
