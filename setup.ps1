# ConstructAI — One-step dependency setup script (Windows PowerShell)
# Run from construction-ai-system root with internet access.

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not (Test-Path "$Root\.env")) {
    Copy-Item "$Root\.env.example" "$Root\.env"
    Write-Host "Created .env from .env.example. Add GEMINI_API_KEY or MySQL URL if needed." -ForegroundColor Cyan
}

Write-Host "`n[1/2] Installing Backend Python Dependencies..." -ForegroundColor Green
$PythonExe = if (Test-Path "C:\Users\matta\anaconda3\python.exe") { "C:\Users\matta\anaconda3\python.exe" } else { "python" }
$VenvPath = "$Root\backend\.venv"
if (-not (Test-Path "$VenvPath\Scripts\python.exe")) {
    & $PythonExe -m venv $VenvPath
}
& "$VenvPath\Scripts\python.exe" -m pip install --upgrade pip
& "$VenvPath\Scripts\python.exe" -m pip install -r "$Root\backend\requirements.txt"

Write-Host "`n[2/2] Installing Frontend Node.js Dependencies..." -ForegroundColor Green
if (Get-Command npm -ErrorAction SilentlyContinue) {
    Push-Location "$Root\frontend"
    npm install
    Pop-Location
} else {
    Write-Host "WARNING: Node.js/npm not found in PATH. Install Node.js LTS from https://nodejs.org and run 'npm install' inside frontend/." -ForegroundColor Yellow
}

Write-Host "`nSetup complete! Start backend with .\start_backend.ps1 and frontend with .\start_frontend.ps1" -ForegroundColor Cyan
