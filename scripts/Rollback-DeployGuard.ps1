# Rollback Helm release after a bad upgrade (DeployGuard demo)
param(
    [string]$ReleaseName = "civictrack",
    [string]$Namespace = "deployguard",
    [int]$NodePort = 30080,
    [int]$HealthRetries = 30
)

$ErrorActionPreference = "Stop"

Write-Host "==> Release history"
helm history $ReleaseName -n $Namespace

Write-Host "==> Rolling back $ReleaseName to previous revision"
helm rollback $ReleaseName -n $Namespace

Write-Host "==> Waiting for rollout"
kubectl rollout status "deployment/$ReleaseName" -n $Namespace --timeout=180s

$healthUrl = "http://127.0.0.1:$NodePort/health"
Write-Host "==> Verifying $healthUrl"
for ($i = 1; $i -le $HealthRetries; $i++) {
    try {
        $response = Invoke-WebRequest -Uri $healthUrl -UseBasicParsing -TimeoutSec 5
        if ($response.StatusCode -eq 200 -and $response.Content -match "healthy") {
            Write-Host "Health OK after rollback (attempt $i)"
            Write-Host "Rollback complete."
            exit 0
        }
    } catch {
        Write-Host "Attempt ${i}/${HealthRetries}: not healthy yet"
        Start-Sleep -Seconds 2
    }
}

Write-Error "Rollback finished but $healthUrl did not return healthy HTTP 200"
exit 1