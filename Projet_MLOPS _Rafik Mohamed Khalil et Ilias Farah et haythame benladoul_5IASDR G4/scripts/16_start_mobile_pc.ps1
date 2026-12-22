param([switch]$BuildExport)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
& (Join-Path $PSScriptRoot '15_start_lab.ps1')

if ($BuildExport -or -not (Test-Path -LiteralPath 'mobile/dist/index.html' -PathType Leaf)) {
    Push-Location mobile
    try {
        if (-not (Test-Path -LiteralPath 'node_modules/.bin/expo.cmd' -PathType Leaf)) {
            npm ci
            if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        }
        npx expo export --platform web --output-dir dist
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    } finally {
        Pop-Location
    }
}

try {
    $market = Invoke-RestMethod 'http://127.0.0.1:8084/api/v1/market/overview' -TimeoutSec 2
} catch {
    $market = $null
}
Write-Host 'Interface mobile : http://127.0.0.1:8084/'
if ($market -and $market.date) { return }
py -3.12 scripts/serve_mobile_preview.py --host 127.0.0.1 --port 8084
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
