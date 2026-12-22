param([string]$Workflow)

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$python = Join-Path (Get-Location) '.orange-venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw "Orange est absent. Exécuter .\scripts\install_orange.ps1."
}
if ($Workflow) {
    $file = Get-Item -LiteralPath $Workflow
    if ($file.PSIsContainer -or $file.Extension -ne '.ows') {
        throw 'Le workflow Orange doit être un fichier .ows.'
    }
    & $python -m Orange.canvas $file.FullName
} else {
    & $python -m Orange.canvas
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
