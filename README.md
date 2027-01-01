# DeployGuard 2.0

**Start here:** [`docs/RUNBOOK.md`](docs/RUNBOOK.md) — local URLs, Jenkins port **5002**, credentials.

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

### Self-healing workflow

```mermaid
sequenceDiagram
  participant U as User
  participant App as CivicTrack
  participant K as Kubernetes
  participant DB as Database
  U->>App: POST /simulate-failure
  App->>App: Liveness /health → 503
  K->>App: Liveness fails → kill pod
  K->>App: Start new pod
  App->>DB: Read complaints (persisted)
  App->>K: /health → 200
  U->>App: UI records recovery seconds
```

### CI/CD pipeline

```mermaid
flowchart TD
  A[Git checkout] --> B[pytest]
  B --> C[Docker build]
  C --> D[Compose up + Newman]
  D --> E[SonarQube]
  E --> F[Docker Hub push]
  F --> G[Helm deploy]
  G --> H[Selenium]
  H --> I[Health verify]
  I --> J[Slack notify]
```

Shared image names: `ci/defaults.env` (`DOCKER_HUB_REPO`, `DOCKER_LOCAL_NAME`). Jenkins writes `reports/docker-image.txt` so Helm pulls the **same** repository that was pushed.

## Setup guide (before accounts)

1. **Code** — clone repo; copy `.env.example` → `.env` (no real secrets in Git).  
2. **Local run** — `docker compose up --build` OR `scripts/Start-DeployGuard.ps1` (K8s).  
3. **Tests** — `pytest`, Newman, Maven Selenium (see `docs/TEST_RESULTS.md`).  
4. **Later** — Docker Hub, Jenkins, SonarQube, Slack webhook, college K8s (see `docs/CHECKLIST.md`).

### HA / multi-replica (Kubernetes)

SQLite uses one replica. For **two replicas**, use PostgreSQL:

```powershell
.\scripts\Start-DeployGuard.ps1 -HaProfile
```

Equivalent: `helm upgrade --install civictrack ./helm/deployguard -f helm/deployguard/values-ha.yaml ...`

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

`Jenkinsfile` stages: checkout → pytest → docker build → compose + **Newman** → Sonar → Docker Hub push → Helm → Selenium → **wait-for-health** verify → Slack. Newman/pytest/verify **fail the build** on error. Sonar/Newman/K8s stages skip when tools/credentials are missing.

| Jenkins credential / env | Purpose |
|--------------------------|---------|
| `DOCKERHUB_CREDENTIALS` | Push `{user}/deployguard-civictrack:tag` |
| SonarQube server + `SonarQube` | Analysis + quality gate |
| `SLACK_WEBHOOK_URL` | Pipeline notify (optional) |

Do **not** store tokens in the repo; use Jenkins credentials and `.env` locally. Full pipeline behavior: **`docs/JENKINS.md`** (Linux agent, credential IDs, HA parameter, Selenium URL).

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