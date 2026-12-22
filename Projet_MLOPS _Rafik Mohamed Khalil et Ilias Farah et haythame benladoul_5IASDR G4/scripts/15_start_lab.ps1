param([string]$LanIp, [switch]$Build)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)

if ($Build) {
    docker compose build api
    if ($LASTEXITCODE -ne 0) { throw "La construction de l'API a échoué." }
}
docker compose up -d --wait api postgres web
if ($LASTEXITCODE -ne 0) { throw 'Docker Compose ne démarre pas.' }
docker compose exec -T web python web/manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) { throw 'Les migrations Django ont échoué.' }

if ($LanIp) {
    Push-Location mobile
    try {
        npx expo export --platform web --output-dir dist
        if ($LASTEXITCODE -ne 0) { throw "L'export Expo a échoué." }
    } finally {
        Pop-Location
    }
    try {
        Invoke-WebRequest "http://${LanIp}:8086/" -TimeoutSec 3 | Out-Null
    } catch {
        Start-Process -FilePath 'py' -ArgumentList @('-3.12','scripts/serve_mobile_preview.py','--host',$LanIp,'--port','8086') -WorkingDirectory (Get-Location).Path -WindowStyle Hidden
    }
    Write-Host "Expo Web : http://${LanIp}:8086/"
}
Write-Host 'Marché : http://localhost:8001/dashboard/'
Write-Host 'Lab : http://localhost:8001/lab/'
Write-Host 'Mobile : http://localhost:8001/lab/mobile/'
Write-Host 'Supervision : http://localhost:8001/admin/ops/'
