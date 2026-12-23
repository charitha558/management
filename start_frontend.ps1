# Start React Vite Frontend Dev Server (http://localhost:5173)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PortableNode = Join-Path (Split-Path -Parent $Root) "tools\node-v22.14.0-win-x64"
if (Test-Path "$PortableNode\npm.cmd") {
    $env:PATH = "$PortableNode;$env:PATH"
}
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Host "Node.js/npm not found. Install Node.js LTS from https://nodejs.org first." -ForegroundColor Red
    exit 1
}
Set-Location "$Root\frontend"
npm run dev
