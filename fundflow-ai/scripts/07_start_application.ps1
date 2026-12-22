$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)

docker compose up -d api web postgres
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host 'API: http://127.0.0.1:8000/docs'
Write-Host 'Web: http://127.0.0.1:8001'
Write-Host 'Admin login credentials are stored in the local .env file.'
