$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
py -3.12 -m fundflow.data.collector --root . --start-year 2016 --end-year (Get-Date).Year
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
