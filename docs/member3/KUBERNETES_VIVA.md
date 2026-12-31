# Member 3 — Kubernetes orchestration, probes & rolling recovery

**Topic:** how the cluster enforces healing for CivicTrack.  
**Owned paths:** `helm/deployguard/`, `k8s/namespace.yaml`, `scripts/Start-DeployGuard.ps1`, `scripts/Rollback-DeployGuard.ps1`.

This note records what the chart already does, what was verified, and the one Helm wiring fix needed for a reliable probe demo.

## What the cluster runs

| Object | Role |
|--------|------|
| Namespace `deployguard` | Isolates the release (`k8s/namespace.yaml`) |
| Helm release `civictrack` | Installs Deployment, Service, PVC |
| Deployment | 1 replica, RollingUpdate `maxUnavailable: 0`, `maxSurge: 1` |
| Liveness | HTTP GET `/health` — failureThreshold 3, period 5s |
| Readiness | HTTP GET `/ready` — same timing; also checks DB in the app |
| PVC | SQLite file at `/data/civictrack.db` (`sqlite:////data/civictrack.db`) |
| Service | NodePort **30080** → container port 5000. No pod IPs in scripts or docs |

`scripts/Start-DeployGuard.ps1` builds `civictrack:<tag>`, applies the namespace, then `helm upgrade --install` with `image.pullPolicy=Never`.  
`scripts/Rollback-DeployGuard.ps1` prints `helm history`, runs `helm rollback`, then waits on `kubectl rollout status`.

Probe paths match the app contract in `resilience/routes.py` (`/health` liveness, `/ready` readiness). That module was left unchanged.

## How to explain in viva (3 sentences)

1. **Wire:** Helm points kubelet at `/health` and `/ready`; the Service publishes NodePort 30080 so the demo never depends on a pod IP.
2. **Heal:** After **Simulate failure**, `/health` returns 503; kubelet restarts the container; the new process clears the in-memory failure flag.
3. **Keep data / undo a bad release:** Complaints stay on the `/data` PVC across restarts and rollouts; a bad Helm revision is undone with `helm rollback`.

## Probe vs restart vs traffic

- **Liveness** answers “should this container be killed?” Failed `/health` → kubelet restart.
- **Readiness** answers “should this pod receive Service traffic?” Failed `/ready` → pod removed from endpoints, container kept.
- Simulated failure makes **both** endpoints return 503, so the pod goes unreadiness and then restarts.

## Persistence

The container runs as UID 10001 with `fsGroup: 10001` and mounts the PVC at `/data`. After a kubelet restart or a Helm rolling upgrade, the same SQLite file is remounted, so a complaint filed before the failure is still listed after recovery.

## Rolling update and rollback

`maxUnavailable: 0` keeps the old pod until the new one is Ready. `maxSurge: 1` allows one extra pod during the rollout.

Demo sequence:

```powershell
.\scripts\Start-DeployGuard.ps1
# optional bad upgrade (instructor-led)
helm upgrade civictrack .\helm\deployguard -n deployguard --set image.tag=does-not-exist
.\scripts\Rollback-DeployGuard.ps1
```

`helm rollback` creates a **new** revision whose spec matches the previous good one. `helm history` shows the rollback as its own row.

## Helm wiring fix (Gunicorn workers)

The image starts Gunicorn with `--workers 2`. Failure state lives in process memory (`resilience/state.py`). With two workers, `/health` can return **200** from the healthy worker and **503** from the failed worker. Liveness needs **three consecutive** failures, so mixed answers delay or skip the restart.

The chart now sets `gunicornWorkers: 1` and overrides the container command so kubelet always hits the same process that handled `POST /simulate-failure`. Dockerfile stays Member 2’s file.

## Verification run (this environment)

| Step | Result |
|------|--------|
| `git pull origin main` | Already up to date at `007a524` |
| `helm lint helm/deployguard` | Pass |
| `pytest tests/ -v` | 8 passed |
| `docker build -t civictrack:2.0.0 .` | Image built |
| Helm install on a local cluster | Pod Ready, PVC Bound, Service NodePort 30080 |
| File complaint → Simulate failure (image default, 2 workers) | Pod restarted; complaint still listed. `/health` mixed 200/503 because failure state is per worker |
| Helm `gunicornWorkers: 1` then Simulate failure | Eight consecutive `/health` 503s; restart count 0 → 1; `/health` and `/ready` 200; complaint still listed |
| Helm upgrade (`APP_VERSION=2.0.1`) | New ReplicaSet Ready; complaint still listed |
| Bad tag `civictrack:does-not-exist` then `helm rollback` | Rolled back to revision 2; complaint still listed |

**NodePort note:** Docker Desktop Kubernetes publishes `localhost:30080`. In this Linux agent, kube-proxy could not program iptables (`iptables-restore` / missing kernel modules), so NodePort was not reachable from the host. The Service object still had `nodePort: 30080`; probes and recovery were checked with `kubectl port-forward`.

## Commands (exam day)

```powershell
docker build -t civictrack:2.0.0 .
.\scripts\Start-DeployGuard.ps1
curl http://localhost:30080/health
curl http://localhost:30080/ready
kubectl get pods -n deployguard -w
.\scripts\Rollback-DeployGuard.ps1
```
