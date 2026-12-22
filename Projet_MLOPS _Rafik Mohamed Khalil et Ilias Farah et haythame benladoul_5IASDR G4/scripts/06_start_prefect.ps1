$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
try {
    $health = Invoke-WebRequest 'http://127.0.0.1:4200/api/health' -TimeoutSec 2
} catch {
    $health = $null
}
Write-Host 'Prefect : http://127.0.0.1:4200/'
if ($health -and $health.Content.Trim() -eq 'true') { return }
py -3.12 -m prefect server start --host 127.0.0.1 --port 4200
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
