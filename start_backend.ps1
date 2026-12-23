# Start FastAPI Backend Server (http://localhost:8000)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Py = "$Root\backend\.venv\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    Write-Host "Virtual environment not found. Run .\setup.ps1 first." -ForegroundColor Red
    exit 1
}
$env:PYTHONPATH = "$Root;$Root\backend"
Set-Location "$Root\backend"
& $Py -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
