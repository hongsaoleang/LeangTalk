# Generate HTTPS certificate for LeangTalk LAN testing.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPy = Join-Path $root "leangcall_backend\venv\Scripts\python.exe"

if (-not (Test-Path $venvPy)) {
  Write-Host "Backend venv not found at $venvPy" -ForegroundColor Red
  exit 1
}

Write-Host "Generating self-signed HTTPS certificate for localhost + 192.168.100.219..." -ForegroundColor Cyan
& $venvPy (Join-Path $root "scripts\generate-cert.py")
Write-Host "Done. You can now run .\start.ps1" -ForegroundColor Green
