# LeangTalk launcher - starts backend (Django runserver, HTTP) + frontend (Vite,
# HTTPS) and opens the app. Vite proxies /api /ws /media to the backend so the
# browser only sees same-origin HTTPS (no mixed content; secure context for
# WebRTC). Run with:  .\start.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root "leangcall_backend"
$frontend = Join-Path $root "leangcall_frontend"
$venvPy = Join-Path $backend "venv\Scripts\python.exe"
$certDir = Join-Path $root "certs"

if (-not (Test-Path $venvPy)) {
  Write-Host "Backend venv not found at $venvPy" -ForegroundColor Red
  Write-Host "Create it with: cd $backend; python -m venv venv; .\venv\Scripts\pip install -r requirements.txt"
  exit 1
}
if (-not (Test-Path (Join-Path $frontend "node_modules"))) {
  Write-Host "Frontend node_modules not found. Running npm install..." -ForegroundColor Yellow
  Push-Location $frontend
  npm install
  Pop-Location
}
if (-not (Test-Path (Join-Path $certDir "cert.pem"))) {
  Write-Host "HTTPS certificate not found. Generating now..." -ForegroundColor Yellow
  & $venvPy (Join-Path $root "scripts\generate-cert.py")
}

# Free ports 8000/5173 in case a stale backend/frontend is still bound (avoids
# the "address already in use" / port-war issues).
foreach ($port in 8000, 5173) {
  Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue |
    ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
}

Write-Host "Starting backend (python manage.py runserver -> http://localhost:8000)..." -ForegroundColor Cyan
Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "Set-Location '$backend'; & '$venvPy' manage.py runserver 0.0.0.0:8000"

Write-Host "Starting frontend (https://localhost:5173 / https://192.168.100.219:5173)..." -ForegroundColor Cyan
Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "Set-Location '$frontend'; npm run dev"

Write-Host "Waiting for servers..." -ForegroundColor Yellow
$ok = $false
for ($i=0; $i -lt 45; $i++) {
  Start-Sleep -Seconds 1
  try { Invoke-WebRequest "http://localhost:8000/api/profile/" -UseBasicParsing -TimeoutSec 3 | Out-Null; $b = $true } catch { $b = ($_.Exception.Response -ne $null) }
  try { Invoke-WebRequest "https://localhost:5173/" -UseBasicParsing -TimeoutSec 3 | Out-Null; $f = $true } catch { $f = ($_.Exception.Response -ne $null) }
  if (($b) -and ($f)) { $ok = $true; break }
}
if ($ok) {
  Write-Host "Opening https://localhost:5173 ..." -ForegroundColor Green
  Start-Process "https://localhost:5173"
} else {
  Write-Host "Servers may still be starting. Open https://localhost:5173 manually." -ForegroundColor Yellow
}
Write-Host "Done. Admin login: leang / leang30122006" -ForegroundColor Green
