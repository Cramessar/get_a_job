# Starts Get a job on this computer and opens it in your browser.
# First run: installs what the app needs (takes a few minutes). Later runs: starts straight away.
# Needs Python 3.12 or newer and Node.js 22 or newer.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $root ".venv"
$python = Join-Path $venv "Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Host "First run: setting up Python packages..."
    python -m venv $venv
    & $python -m pip install --quiet -r (Join-Path $root "backend\requirements.txt")
    Write-Host "Installing the app's browser..."
    & $python -m playwright install chromium
}

if (-not (Test-Path (Join-Path $root "frontend\dist\index.html"))) {
    Write-Host "First run: building the website..."
    Push-Location (Join-Path $root "frontend")
    npm ci
    npm run build
    Pop-Location
}

$port = 8765
$envFile = Join-Path $root ".env"
if (Test-Path $envFile) {
    $line = Get-Content $envFile | Where-Object { $_ -match "^GAJ_PORT=(\d+)" } | Select-Object -First 1
    if ($line) { $port = [int]($line -replace "^GAJ_PORT=", "") }
}

Write-Host "Get a job is starting at http://127.0.0.1:$port  (close this window to stop it)"
Start-Job { param($url) Start-Sleep -Seconds 3; Start-Process $url } -ArgumentList "http://127.0.0.1:$port" | Out-Null
Push-Location (Join-Path $root "backend")
& $python -m uvicorn main:app --host 127.0.0.1 --port $port
Pop-Location
