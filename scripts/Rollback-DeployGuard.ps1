# Rollback Helm release after a bad upgrade (DeployGuard demo)
param(
    [string]$ReleaseName = "civictrack",
    [string]$Namespace = "deployguard"
)

$ErrorActionPreference = "Stop"

Write-Host "==> Release history"
helm history $ReleaseName -n $Namespace

Write-Host "==> Rolling back $ReleaseName to previous revision"
helm rollback $ReleaseName -n $Namespace

Write-Host "==> Waiting for rollout"
kubectl rollout status deployment/$ReleaseName -n $Namespace --timeout=180s

Write-Host "Rollback complete."