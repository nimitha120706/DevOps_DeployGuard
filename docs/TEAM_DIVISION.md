# DeployGuard 2.0 — four-member work split

Push **only your section**, then stop at your **BREAK** line. Next member: `git pull`, set **your** `git config user.name` / `user.email`, commit your files, push.

| # | Owner (edit names) | Scope | Paths |
|---|-------------------|-------|-------|
| **1** | **Nimitha Mahesh** | Flask app, DB, REST, UI, unit tests | `app.py`, `config.py`, `models.py`, `requirements.txt`, `templates/`, `static/`, `tests/`, root `.gitignore` |
| **2** | _Member 2 name_ | Docker & local runtime | `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `.env.example` |
| **3** | _Member 3 name_ | Kubernetes & Helm | `helm/deployguard/`, `k8s/`, `scripts/` |
| **4** | _Member 4 name_ | CI/CD, quality, docs | `Jenkinsfile`, `sonar-project.properties`, `postman/`, `selenium-tests/`, `docs/*` (except this file until Member 4 owns docs), `README.md` |

## Push order

1. Nimitha → **BREAK 1** (stop after push)
2. Member 2 → **BREAK 2**
3. Member 3 → **BREAK 3**
4. Member 4 → final README + academic docs

## Stash for shared laptop

If one PC is used for all pushes, after each BREAK the next person may run:

```bash
git pull origin main
git stash list   # optional: pop "DEPLOYGUARD_MEMBER_2_4_PENDING"
```

Pending work for members 2–4 may be kept in a local stash named `DEPLOYGUARD_MEMBER_2_4_PENDING` (not pushed to Git).