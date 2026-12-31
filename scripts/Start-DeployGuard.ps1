# DeployGuard 2.0 — local Kubernetes stack (no hardcoded pod IPs)
param(
    [string]$ReleaseName = "civictrack",
    [string]$Namespace = "deployguard",
    [string]$ImageTag = "2.0.0",
    [int]$NodePort = 30080,
    [switch]$HaProfile
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

# Optional: load shared defaults from ci/defaults.env (no secrets)
$DefaultsFile = Join-Path $RepoRoot "ci/defaults.env"
if (Test-Path $DefaultsFile) {
    Get-Content $DefaultsFile | ForEach-Object {
        if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$') {
            Set-Variable -Name $Matches[1] -Value $Matches[2].Trim() -Scope Script -ErrorAction SilentlyContinue
        }
    }
    if ($DOCKER_IMAGE_TAG) { $ImageTag = $DOCKER_IMAGE_TAG }
    if ($K8S_NODE_PORT) { $NodePort = [int]$K8S_NODE_PORT }
    if ($DOCKER_LOCAL_NAME) { $LocalImage = $DOCKER_LOCAL_NAME } else { $LocalImage = "civictrack" }
} else {
    $LocalImage = "civictrack"
}

Write-Host "==> Building Docker image ${LocalImage}:$ImageTag"
docker build -t "${LocalImage}:$ImageTag" .

Write-Host "==> Ensuring namespace $Namespace"
kubectl apply -f k8s/namespace.yaml

$HelmArgs = @(
    "upgrade", "--install", $ReleaseName, "./helm/deployguard",
    "-n", $Namespace, "--create-namespace",
    "--set", "image.repository=$LocalImage",
    "--set", "image.tag=$ImageTag",
    "--set", "image.pullPolicy=Never",
    "--set", "service.nodePort=$NodePort",
    "--wait", "--timeout", "5m"
)

if ($HaProfile) {
    Write-Host "==> HA profile: PostgreSQL + 2 replicas"
    $HelmArgs += "-f", "helm/deployguard/values-ha.yaml"
} else {
    $HelmArgs += "--set", "replicaCount=1"
}

Write-Host "==> Helm $($HelmArgs -join ' ')"
& helm @HelmArgs

Write-Host ""
Write-Host "CivicTrack URL (NodePort): http://localhost:$NodePort"
Write-Host "Health:                  http://localhost:$NodePort/health"
Write-Host "HA mode:                 scripts/Start-DeployGuard.ps1 -HaProfile"
Write-Host "Rollback demo:           scripts/Rollback-DeployGuard.ps1 -NodePort $NodePort"