$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

py -3.12 -m dvc repro
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$ready = $false
try {
    Invoke-WebRequest -Uri 'http://127.0.0.1:4200/api/health' -UseBasicParsing -TimeoutSec 2 | Out-Null
    $ready = $true
} catch {
    $prefectPython = py -3.12 -c "import sys; print(sys.executable)"
    Start-Process -WindowStyle Hidden -FilePath $prefectPython -ArgumentList @('-m','prefect','server','start','--host','127.0.0.1') -WorkingDirectory $root -RedirectStandardOutput (Join-Path $root 'logs-prefect-server.txt') -RedirectStandardError (Join-Path $root 'logs-prefect-server-error.txt') | Out-Null
}

for ($attempt = 0; $attempt -lt 40 -and -not $ready; $attempt++) {
    Start-Sleep -Seconds 1
    try {
        Invoke-WebRequest -Uri 'http://127.0.0.1:4200/api/health' -UseBasicParsing -TimeoutSec 2 | Out-Null
        $ready = $true
    } catch { }
}
if (-not $ready) { throw 'Le serveur Prefect ne répond pas sur 127.0.0.1:4200.' }

$env:PREFECT_API_URL = 'http://127.0.0.1:4200/api'
py -3.12 -c "from fundflow.orchestration.flows import fundflow_training_flow; fundflow_training_flow('.')"
exit $LASTEXITCODE
