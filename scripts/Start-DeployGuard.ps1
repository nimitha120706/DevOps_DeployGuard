# DeployGuard 2.0 — local Kubernetes stack (no hardcoded pod IPs)
param(
    [string]$ReleaseName = "civictrack",
    [string]$Namespace = "deployguard",
    [string]$ImageTag = "2.0.0",
    [int]$NodePort = 30080
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

Write-Host "==> Building Docker image civictrack:$ImageTag"
docker build -t "civictrack:$ImageTag" .

Write-Host "==> Ensuring namespace $Namespace"
kubectl apply -f k8s/namespace.yaml

Write-Host "==> Helm upgrade --install $ReleaseName"
helm upgrade --install $ReleaseName ./helm/deployguard `
    -n $Namespace --create-namespace `
    --set image.repository=civictrack `
    --set image.tag=$ImageTag `
    --set image.pullPolicy=Never `
    --set service.nodePort=$NodePort `
    --set replicaCount=1 `
    --wait --timeout 5m

Write-Host ""
Write-Host "CivicTrack URL (NodePort): http://localhost:$NodePort"
Write-Host "Health:                  http://localhost:$NodePort/health"
Write-Host "Rollback demo:           scripts/Rollback-DeployGuard.ps1"