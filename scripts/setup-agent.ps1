# Installs the bridge and the openJiuwen computer-use agent it drives (Windows).
param([string]$CuDir = "$env:USERPROFILE\.openskydive\computer-use")
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { throw "uv is needed: https://docs.astral.sh/uv/" }
if (-not (Test-Path "$CuDir\.git")) { git clone --depth 1 https://github.com/openJiuwen-ai/computer-use $CuDir }
Push-Location "$Root\bridge"
if (-not (Test-Path .venv)) { uv venv --python 3.12 }
uv pip install --python .venv -e ".[dev,mcp]" -e "$CuDir[agent]" opentelemetry-exporter-otlp-proto-common
Push-Location $CuDir; & "$Root\bridge\.venv\Scripts\computer-use-build.exe"; Pop-Location
Pop-Location
Write-Host "Done."
