$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
py -3.12 -m fundflow.ml.run --root .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
