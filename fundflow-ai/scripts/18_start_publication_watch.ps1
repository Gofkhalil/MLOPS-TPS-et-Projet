param([switch]$Once)

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:PREFECT_API_URL = 'http://127.0.0.1:4200/api'
try {
    Invoke-WebRequest "$env:PREFECT_API_URL/health" -TimeoutSec 3 | Out-Null
} catch {
    throw 'Démarre Prefect avec .\scripts\start_fundflow.ps1 prefect.'
}
$options = @()
if ($Once) { $options += '--once' }
py -3.12 -m fundflow.orchestration.publication_watch @options
exit $LASTEXITCODE
