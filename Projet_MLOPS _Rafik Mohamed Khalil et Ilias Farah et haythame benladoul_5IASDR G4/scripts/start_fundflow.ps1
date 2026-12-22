param(
    [Parameter(Position = 0)]
    [ValidateSet('liste', 'mobile', 'prefect', 'mlflow', 'orange', 'soutenance', 'vite', 'docker')]
    [string]$Service = 'liste'
)

$ErrorActionPreference = 'Stop'
$launchers = @{
    mobile = '16_start_mobile_pc.ps1'
    prefect = '06_start_prefect.ps1'
    mlflow = '05_start_mlflow.ps1'
    orange = '17_start_orange.ps1'
    vite = '11_start_presentation.ps1'
    docker = '15_start_lab.ps1'
}

if ($Service -eq 'liste') {
    Write-Host @'
mobile     Interface mobile sur PC       http://127.0.0.1:8084/
prefect    Tableau de bord Prefect       http://127.0.0.1:4200/
mlflow     Expériences et registre       http://127.0.0.1:5001/
orange     Orange Data Mining            Application Windows
soutenance Présentation HTML finale      Fichier local
vite       Présentation Vite             http://127.0.0.1:5173/
docker     FastAPI, Django, PostgreSQL   http://127.0.0.1:8001/
'@
    return
}

if ($Service -eq 'soutenance') {
    $root = Split-Path $PSScriptRoot -Parent
    Invoke-Item -LiteralPath (Join-Path $root 'FundFlow_AI_Soutenance_V4_Compact_Premium.html')
    return
}

& (Join-Path $PSScriptRoot $launchers[$Service])
