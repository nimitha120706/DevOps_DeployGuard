# DeployGuard 2.0 — live demo script (≈15 minutes)

## Before class

- Docker Desktop running; optional: minikube/kind + `kubectl` + `helm`.
- Copy `.env.example` → `.env`; set `SLACK_WEBHOOK_URL` if demonstrating alerts.
- Build: `docker compose up --build` **or** `.\scripts\Start-DeployGuard.ps1`.

## Act 0 — Selenium login (2 min, optional on projector)

1. Show Jenkins **Selenium** stage or run `mvn test` locally — Chrome opens `/login`.
2. Demo user `civictrack-demo` / password from `.env` → **System status** dashboard.
3. Mention invalid-password and logout cases in `LoginAutomationTest`.

## Act 1 — CivicTrack baseline (3 min)

1. Open app URL (`http://127.0.0.1:5000` or NodePort `30080`).
2. File a complaint (category: **Road Problems**).
3. Open `/dashboard` — show `/api/status` JSON and healthy `/health`.

## Act 2 — Failure detection (4 min)

4. Explain liveness vs readiness (`GET /api/resilience`).
5. Click **Simulate failure** (or `curl -X POST …/simulate-failure`).
6. Show `/health` → **503**; optional Slack message in channel.
7. On **Kubernetes**: watch `kubectl get pods -w` — pod restarts; complaints still listed after recovery.
8. On **Docker only**: restart civictrack container; note in-memory failure clears — K8s story is stronger on cluster.

## Act 3 — Persistence (2 min)

9. Refresh home — complaint ID unchanged (database volume / PVC).

## Act 4 — CI/CD slide (3 min)

10. Walk `Jenkinsfile` stages on projector; show last build artifacts (`reports/junit-pytest.xml`, Newman XML) if available.

## Act 5 — Rollback (3 min, K8s)

11. `helm upgrade` with a bad image tag (instructor-led), then `.\scripts\Rollback-DeployGuard.ps1`.

## Q&A hooks

- Why Gunicorn + non-root in Dockerfile?
- Why NodePort instead of pod IP?
- What SonarQube / Newman / Selenium each guard?