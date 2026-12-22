$ErrorActionPreference = 'Stop'
Write-Host 'FundFlow AI — vérification de l’environnement'
py -3.12 --version
git --version
docker --version
node --version
if ($LASTEXITCODE -ne 0) { throw 'Un prérequis est absent.' }
