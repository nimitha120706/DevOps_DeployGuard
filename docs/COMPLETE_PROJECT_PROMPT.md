# DeployGuard 2.0 — master project prompt

Single-repo integration is **complete on `main`**. Use this file for onboarding; four-member BREAK flow is optional history.

- **Repo:** https://github.com/nimitha120706/DevOps_DeployGuard  
- **Run:** `docker compose up --build` or `scripts/Start-DeployGuard.ps1`  
- **Docs:** `README.md`, `docs/DEMO_PLAN.md`, `docs/CHECKLIST.md`  

## Member topics (viva)

| # | Topic | Paths | Status |
|---|-------|-------|--------|
| 1 | Failure detection, self-healing, Slack | `resilience/`, app UI | Done |
| 2 | Docker / compose | `Dockerfile`, `docker-compose.yml` | Done |
| 3 | Kubernetes / Helm | `helm/deployguard/`, `scripts/` | Done |
| 4 | Jenkins, Sonar, Newman, Selenium, docs | `Jenkinsfile`, `postman/`, `selenium-tests/`, `docs/` | Done |

## Core story

Simulate failure → `/health` 503 → orchestrator restart → data persists → measure recovery in UI.

## Rules

- No secrets in Git; use `.env` and Jenkins credentials.  
- Revoke any PAT shared in chat.  
- Honest checklist: distinguish cloud pytest vs laptop Docker/K8s.

See team’s full syllabus table in `docs/SYLLABUS_MAPPING.md`.