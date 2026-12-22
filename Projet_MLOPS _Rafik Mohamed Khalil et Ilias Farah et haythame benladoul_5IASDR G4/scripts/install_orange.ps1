$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path '.orange-venv\Scripts\python.exe')) { py -3.12 -m venv .orange-venv }
& .\.orange-venv\Scripts\python.exe -m pip install --upgrade pip
& .\.orange-venv\Scripts\python.exe -m pip install -r orange\requirements.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
