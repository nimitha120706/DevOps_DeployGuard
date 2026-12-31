# Member 1 — Nimitha Mahesh

## DevOps laboratory topic (primary project theme)

**Automated Failure Detection, Health-Probe Contract & Self-Healing Application Layer**

This is the **main DeployGuard 2.0 theme**, not a generic CRUD app. CivicTrack exists only as the **workload under test**.

## Problem addressed

Production systems must survive process-level failures without manual `kubectl delete pod`. Kubernetes needs HTTP endpoints that truthfully report liveness and readiness. DeployGuard implements that contract and proves recovery with measurable downtime.

## Your implementation ownership

| Deliverable | Location |
|-------------|----------|
| Failure state model | `resilience/state.py` |
| Liveness `/health`, readiness `/ready` | `resilience/routes.py` |
| Controlled outage `POST /simulate-failure` | `resilience/routes.py` |
| Probe + K8s narrative API | `GET /api/resilience` |
| Runtime status for dashboard | `GET /api/status` |
| Browser recovery timer | `static/deployguard-demo.js` |
| Resilience dashboard UI | `templates/dashboard.html` |
| Automated proof | `tests/test_resilience.py` |

## How to explain in viva (3 sentences)

1. **Detection:** Liveness hits `/health`; simulated failure returns HTTP 503 so Kubernetes marks the pod unhealthy.
2. **Action:** Kubelet terminates the container and starts a new one (self-heal).
3. **Verification:** The UI polls `/health`, measures seconds until 200 again; complaint rows remain in the DB.

## Integration with teammates

| Member | Topic | Connects to your work |
|--------|-------|------------------------|
| 2 | Docker image & compose | Runs your endpoints inside containers |
| 3 | Helm probes & rollouts | Wires YAML `livenessProbe` to your `/health` |
| 4 | Jenkins + tests | Newman/Selenium hit `/health` after deploy |

## Demo commands (exam day)

```bash
curl -s http://localhost:5000/api/resilience | python -m json.tool
curl -s http://localhost:5000/health
curl -X POST http://localhost:5000/simulate-failure
curl -s http://localhost:5000/health   # expect 503 until pod restarts on K8s
```

## Syllabus tools touching **your** topic

- **Kubernetes** — consumes your health endpoints (configured by Member 3)
- **Docker** — packages your process (Member 2)
- **Slack** — **you own this:** Incoming Webhook alert on `POST /simulate-failure` (`resilience/slack_notify.py`, see `docs/nimitha/SLACK_SETUP.md`)
- **Git / GitHub** — your commit history on `resilience/` and tests
- **Postman** — can assert `/health` and failure response (collection from Member 4)