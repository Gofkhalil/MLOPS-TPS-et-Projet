[CmdletBinding()]
param([string]$ProjectPath = (Get-Location).Path)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $ProjectPath).Path
if (-not (Test-Path -LiteralPath $root -PathType Container)) { throw 'ProjectPath doit etre un dossier.' }
if (-not ((Test-Path (Join-Path $root 'README.md')) -or (Test-Path (Join-Path $root 'dvc.yaml')) -or (Test-Path (Join-Path $root 'mobile')) -or (Test-Path (Join-Path $root 'web')))) { throw 'Ouvre le terminal a la racine du projet FundFlow puis relance ce script.' }
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$desktop = [Environment]::GetFolderPath('Desktop')
if (-not $desktop -or -not (Test-Path -LiteralPath $desktop)) { $desktop = $env:USERPROFILE }
$zip = Join-Path $desktop "FundFlow-Partage-$stamp.zip"
$stage = Join-Path ([System.IO.Path]::GetTempPath()) ("FundFlow-Partage-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage | Out-Null
$script:bytes = 0L
$script:count = 0
$script:skipped = New-Object 'System.Collections.Generic.List[string]'
$script:copied = New-Object 'System.Collections.Generic.List[string]'
$script:seen = @{}
$maxFile = 20MB
$maxTotal = 150MB
$skipDirs = @('.git','.dvc','.venv','venv','env','node_modules','__pycache__','.pytest_cache','.mypy_cache','.ruff_cache','.expo','.next','dist','build','coverage','htmlcov','mlruns','mlartifacts','mlflow_artifacts','postgres_data','pgdata','secrets','credentials','backups','docker-data','storage','vendor')
$allowed = @('.py','.ps1','.sh','.bat','.cmd','.md','.rst','.txt','.json','.jsonl','.yaml','.yml','.toml','.ini','.cfg','.sql','.csv','.tsv','.parquet','.xlsx','.xls','.ows','.html','.css','.scss','.js','.jsx','.ts','.tsx','.vue','.svg','.png','.jpg','.jpeg','.webp','.gif','.pdf','.pptx','.mmd','.dot','.lock','.dvc')
function Add-ProjectFile($file) {
    $rel = $file.FullName.Substring($root.TrimEnd('\','/').Length).TrimStart('\','/')
    if ($script:seen.ContainsKey($rel)) { return }
    $script:seen[$rel] = $true
    if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { return }
    $name = $file.Name
    if ($name -match '(?i)(^\.env($|\.)|^\.npmrc$|^\.pypirc$|^\.netrc$|^\.git-credentials$|^\.gitconfig$|^\.ssh|(^|[._-])(secret[s]?|credential[s]?|password[s]?|token[s]?|api[_-]?key|private[_-]?key)([._-]|$)|^id_(rsa|ed25519))') { return }
    if ($name -match '(?i)\.(pem|key|pfx|p12|crt|sqlite3?|db|log|pkl|pickle|joblib|onnx|pt|pth|bin|safetensors|zip|7z|tar|gz)$') { return }
    if (($allowed -notcontains $file.Extension.ToLowerInvariant()) -and ($name -notmatch '^(Dockerfile(\..+)?|Makefile|MLproject|\.gitignore|\.dockerignore|\.dvcignore)$')) { return }
    if ($file.Length -gt $maxFile -or ($script:bytes + $file.Length) -gt $maxTotal) { $script:skipped.Add($rel + ' : taille'); return }
    $dest = Join-Path $stage $rel
    try {
        New-Item -ItemType Directory -Path (Split-Path -Parent $dest) -Force | Out-Null
        Copy-Item -LiteralPath $file.FullName -Destination $dest -Force
        $script:bytes += $file.Length
        $script:count++
        $script:copied.Add($rel)
    } catch { $script:skipped.Add($rel + ' : lecture impossible') }
}
function Visit-ProjectFolder([string]$dir) {
    foreach ($entry in @(Get-ChildItem -LiteralPath $dir -Force -ErrorAction SilentlyContinue)) {
        if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) { continue }
        if ($entry.PSIsContainer) {
            $rel = $entry.FullName.Substring($root.TrimEnd('\','/').Length).TrimStart('\','/')
            if ($skipDirs -contains $entry.Name -or $entry.Name -match '^\.(git|venv|cache)' -or $rel -match '(?i)^data[\\/](raw|external|downloads)([\\/]|$)') { continue }
            Visit-ProjectFolder $entry.FullName
        } else { Add-ProjectFile $entry }
    }
}
Write-Host 'Collecte des fichiers utiles (aucun entrainement, aucune installation)...' -ForegroundColor Cyan
foreach ($file in @(Get-ChildItem -LiteralPath $root -File -Force)) { Add-ProjectFile $file }
foreach ($priority in @('docs','reports','evidence','screenshots','presentation','artifacts','src','web','api','mobile','scripts','tests')) {
    $p = Join-Path $root $priority
    if (Test-Path -LiteralPath $p -PathType Container) { Visit-ProjectFolder $p }
}
Visit-ProjectFolder $root
$proof = Join-Path $stage '_diagnostic_collecte'
New-Item -ItemType Directory -Path $proof -Force | Out-Null
function Save-Command([string]$exe,[string[]]$arguments,[string]$filename) {
    if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { return }
    try {
        $out = & $exe @arguments 2>&1 | Out-String -Width 220
        $code = $LASTEXITCODE
        @("Commande : $exe $($arguments -join ' ')","Code de retour : $code",$out) | Set-Content -LiteralPath (Join-Path $proof $filename) -Encoding UTF8
    } catch { "Commande indisponible ou erreur : $($_.Exception.Message)" | Set-Content -LiteralPath (Join-Path $proof $filename) -Encoding UTF8 }
}
Push-Location -LiteralPath $root
try {
    Save-Command 'git' @('log','-15','--oneline') 'git-log.txt'
    Save-Command 'git' @('status','--short') 'git-status.txt'
    Save-Command 'dvc' @('dag') 'dvc-dag.txt'
    Save-Command 'docker' @('compose','ps') 'docker-compose-ps.txt'
    if (Get-Command kubectl -ErrorAction SilentlyContinue) {
        $context = (& kubectl config current-context 2>$null | Out-String).Trim()
        if ($context -like 'kind-*') {
            Save-Command 'kubectl' @('--context',$context,'--request-timeout=5s','get','pods,deployments,services','-n','fundflow') 'kubernetes-local.txt'
        }
    }
} finally { Pop-Location }
$script:copied | Sort-Object | Set-Content -LiteralPath (Join-Path $proof 'fichiers-copies.txt') -Encoding UTF8
@('Fichiers ignores en raison de leur taille ou dune erreur :') + @($script:skipped.ToArray()) | Set-Content -LiteralPath (Join-Path $proof 'fichiers-ignores.txt') -Encoding UTF8
@('Archive de travail pour la soutenance FundFlow.', 'Les dependances, bases locales, poids de modeles et noms de fichiers sensibles usuels sont exclus.', 'Les captures existantes sont copiees ; aucune nouvelle capture GUI nest creee.', 'Relire les fichiers avant partage : un secret peut etre ecrit dans un fichier de code, de configuration, de rapport ou une image.', 'Ne pas partager de donnees privees ni de secrets.') | Set-Content -LiteralPath (Join-Path $stage 'LIRE-AVANT-PARTAGE.txt') -Encoding UTF8
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip -CompressionLevel Optimal
Write-Host "Archive creee : $zip" -ForegroundColor Green
Write-Host "Fichiers copies : $script:count ; taille avant compression : $([math]::Round($script:bytes/1MB,1)) Mo"
Write-Host 'Verifie le ZIP avant de le partager. Le projet original na pas ete modifie.' -ForegroundColor Yellow
Remove-Item -LiteralPath $stage -Recurse -Force
