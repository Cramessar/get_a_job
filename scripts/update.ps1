# Run after pulling new code: refreshes the Python packages and rebuilds the website.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
& (Join-Path $root ".venv\Scripts\python.exe") -m pip install --quiet -r (Join-Path $root "backend\requirements.txt")
& (Join-Path $root ".venv\Scripts\python.exe") -m playwright install chromium
Push-Location (Join-Path $root "frontend")
npm ci
npm run build
Pop-Location
Write-Host "Updated. Start the app with scripts\start.ps1"
