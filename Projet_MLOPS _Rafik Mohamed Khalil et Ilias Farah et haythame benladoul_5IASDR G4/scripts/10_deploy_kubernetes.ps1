$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Get-Command kind -ErrorAction SilentlyContinue)) { throw 'kind est requis.' }
if (-not (Get-Command kubectl -ErrorAction SilentlyContinue)) { throw 'kubectl est requis.' }
if (-not (kind get clusters | Select-String '^fundflow$')) { kind create cluster --name fundflow }
docker build -t fundflow-api:local .
kind load docker-image fundflow-api:local --name fundflow
kubectl create secret generic fundflow-api-auth --from-literal=api-key=$env:FUNDFLOW_API_KEY --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f k8s/api-deployment.yaml
