# LeangTalk — trust the local HTTPS certificate (one-time).
# Makes the browser show a green lock on https://localhost and https://192.168.100.219
# instead of the "Your connection is not private / unsafe" warning.
# Double-click this file (or run: powershell -ExecutionPolicy Bypass -File .\trust-cert.ps1)
# It will ask for administrator permission — click Yes. That's the only thing you do.
#Requires -Version 5.1
$ErrorActionPreference = "Stop"

$cert = Join-Path $PSScriptRoot "certs\cert.pem"
if (-not (Test-Path $cert)) {
  Write-Host "Certificate not found at $cert" -ForegroundColor Red
  Write-Host "Run .\setup-https.ps1 first to generate it." -ForegroundColor Yellow
  Read-Host "Press Enter to close"; exit 1
}

# Self-elevate to administrator if we're not already running as admin.
$id = [System.Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object System.Security.Principal.WindowsPrincipal($id)
if (-not $principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) {
  Write-Host "Asking for administrator permission (click Yes)..." -ForegroundColor Yellow
  Start-Process powershell -Verb RunAs -ArgumentList "-NoExit","-ExecutionPolicy","Bypass","-File","`"$PSCommandPath`""
  exit
}

Write-Host "Installing LeangTalk certificate into Trusted Root..." -ForegroundColor Cyan
$certutil = Join-Path $env:SystemRoot "System32\certutil.exe"
& $certutil -addstore -f Root $cert
if ($LASTEXITCODE -eq 0) {
  Write-Host ""
  Write-Host "SUCCESS — your browser now trusts https://localhost and https://192.168.100.219" -ForegroundColor Green
  Write-Host "1) Fully close and reopen your browser." -ForegroundColor Green
  Write-Host "2) Open https://localhost:5173 — you will see a lock with NO warning." -ForegroundColor Green
  Write-Host "3) Camera/microphone will now work." -ForegroundColor Green
} else {
  Write-Host "Install failed (exit code $LASTEXITCODE)." -ForegroundColor Red
}
Read-Host "Press Enter to close"
