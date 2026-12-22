$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$port = 5001
foreach ($candidate in 5001, 5002) {
    $url = "http://127.0.0.1:${candidate}"
    try {
        $model = Invoke-RestMethod "$url/api/2.0/mlflow/registered-models/get?name=FundFlow-Regression" -TimeoutSec 2
        if ($model.registered_model.name -eq 'FundFlow-Regression') {
            Write-Host "MLflow : $url/"
            return
        }
    } catch {}
    if (-not (Get-NetTCPConnection -LocalPort $candidate -State Listen -ErrorAction SilentlyContinue)) {
        $port = $candidate
        break
    }
    if ($candidate -eq 5002) { throw 'Ports MLflow 5001 et 5002 occupés par des services sans le registre FundFlow.' }
}
if (-not (Test-Path -LiteralPath 'mlflow.db' -PathType Leaf)) {
    throw 'Base mlflow.db introuvable. Restaurer la base existante avant de démarrer MLflow.'
}
Write-Host "MLflow : http://127.0.0.1:${port}/"
py -3.12 -m mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlruns --host 127.0.0.1 --port $port
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
