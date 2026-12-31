# DeployGuard 2.0

**Intelligent application resilience** lab platform (BCSDOL507 DevOps) using **CivicTrack** — a citizen complaint demo app — to exercise failure detection, self-healing, containers, Kubernetes, and CI/CD.

## Architecture (high level)

```mermaid
flowchart LR
  User --> CivicTrack
  CivicTrack --> DB[(SQLite / PostgreSQL)]
  CivicTrack --> Probes["/health & /ready"]
  Probes --> K8s[Kubelet liveness/readiness]
  K8s -->|restart on 503| CivicTrack
  Jenkins --> Docker
  Jenkins --> Helm
  Jenkins --> Tests[pytest / Newman / Selenium]
```

## Quick start

### Docker Compose (local)

```bash
cp .env.example .env   # optional; edit Slack webhook if needed
docker compose up --build
```

Open http://127.0.0.1:5000 — dashboard at `/dashboard`.

### Kubernetes (Helm)

```powershell
# Windows — builds image, applies namespace, installs chart on NodePort 30080
.\scripts\Start-DeployGuard.ps1
```

```bash
docker build -t civictrack:2.0.0 .
kubectl apply -f k8s/namespace.yaml
helm upgrade --install civictrack ./helm/deployguard -n deployguard --create-namespace \
  --set image.pullPolicy=Never --set image.tag=2.0.0
```

http://localhost:30080

### Self-healing demo

1. Set `DEMO_ENABLED=true` (default in compose/chart).
2. Submit a complaint (persists in DB).
3. Click **Simulate failure** → `POST /simulate-failure`.
4. `GET /health` returns **503** until the process restarts (Kubernetes liveness) or you restart the container manually in Docker.
5. Data remains in the database; UI polls recovery time (`static/deployguard-demo.js`).

## Key endpoints

| Endpoint | Role |
|----------|------|
| `GET /health` | Liveness |
| `GET /ready` | Readiness (+ DB) |
| `GET /api/resilience` | Probe contract for viva |
| `POST /simulate-failure` | Demo failure (403 if demo off) |
| `GET/POST /api/complaints` | REST CRUD |

## Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
newman run postman/DeployGuard.postman_collection.json --env-var baseUrl=http://127.0.0.1:5000
cd selenium-tests && mvn -Dtest.baseUrl=http://127.0.0.1:5000 test
```

## CI/CD

`Jenkinsfile` defines stages: checkout → pytest → SonarQube → Newman → docker build/push → Helm → Selenium → verify → Slack. Stages **skip automatically** when tools/credentials are absent on the agent (honest for lab laptops vs college Jenkins).

Configure Jenkins credentials: `DOCKERHUB_CREDENTIALS`, Sonar `SonarQube`, optional `SLACK_WEBHOOK_URL`.

## Documentation

| Doc | Purpose |
|-----|---------|
| `docs/TEAM_DIVISION.md` | Original four-member split |
| `docs/COMPLETE_PROJECT_PROMPT.md` | Master prompt / onboarding |
| `docs/DEMO_PLAN.md` | Live demo script |
| `docs/ACADEMIC_REPORT.md` | Report template |
| `docs/SYLLABUS_MAPPING.md` | Tool → experiment mapping |
| `docs/CHECKLIST.md` | What was tested vs needs local infra |
| `docs/nimitha/TOPIC_FAILURE_DETECTION_AND_SELF_HEALING.md` | Member 1 deep dive |

## License

Academic lab use — BMSCE Section D.