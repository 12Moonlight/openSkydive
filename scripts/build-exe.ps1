# Builds the openSkydive installer for Windows (an NSIS setup .exe). The installer includes the agent's
# runtime (scripts\bundle-runtime.ps1), so the app runs without a checkout.
# Usage: scripts\build-exe.ps1 [-Install]
#   -Install  also runs the installer silently for the current user
# Needs Rust (https://rustup.rs), Node.js and the Visual Studio C++ Build Tools. The installer is
# unsigned, so SmartScreen warns on first run: More info > Run anyway.
param([switch]$Install)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

function Need($what, $how) { throw "Building openSkydive needs $what. $how" }
if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) { Need "Rust" "Install it from https://rustup.rs" }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { Need "Node.js" "Install it from https://nodejs.org" }

if (-not (Test-Path node_modules)) { npm ci; if ($LASTEXITCODE) { exit $LASTEXITCODE } }
& "$Root\scripts\bundle-runtime.ps1"
npx tauri build --bundles nsis --config src-tauri\tauri.runtime.conf.json
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$userPath = $env:PYTHONPATH
$env:PYTHONPATH = "$Root\src-tauri\target\release\bridge"
try { & "src-tauri\target\release\bridge\runtime\python.exe" -B -s "$Root\scripts\check_runtime.py"; $failed = $LASTEXITCODE }
finally { $env:PYTHONPATH = $userPath }
if ($failed) { throw "The installer's copy of the agent runtime is incomplete." }

$exe = Get-ChildItem "src-tauri\target\release\bundle\nsis\*-setup.exe" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
Write-Host ""
Write-Host "Installer: $($exe.FullName)"

if ($Install) {
  Start-Process -FilePath $exe.FullName -ArgumentList "/S" -Wait
  Write-Host "Installed for the current user."
}
