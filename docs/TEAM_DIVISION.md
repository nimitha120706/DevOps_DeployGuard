# DeployGuard 2.0 — four-member work split (by DevOps topic)

Push **only your section**, then stop at your **BREAK**. Next member: `git pull`, set **your** `git config user.name` / `user.email`, commit, push.

| # | Owner | **DevOps topic (for report & viva)** | Paths |
|---|--------|--------------------------------------|-------|
| **1** | **Nimitha Mahesh** | **Failure detection, self-healing application layer & Slack resilience alerts** *(main theme + **Slack**)* | `resilience/` *(incl. `slack_notify.py`)*, `.env.example` *(Slack vars)*, `static/deployguard-demo.js`, `static/dashboard.js`, `tests/test_resilience.py`, `docs/nimitha/`, `civictrack/` + `models.py` + `app.py` |
| **2** | _Name_ | **Containerization & reproducible runtime artifacts** | `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `.env.example` |
| **3** | _Name_ | **Kubernetes orchestration, probes & rolling recovery** | `helm/deployguard/`, `k8s/`, `scripts/` |
| **4** | _Name_ | **CI/CD pipeline, quality gates & automated verification** *(no Slack — owned by Member 1)* | `Jenkinsfile`, `sonar-project.properties`, `postman/`, `selenium-tests/`, `tests/test_app.py`, `README.md`, remaining `docs/` |

## Focus for faculty

- **Nimitha** = why the system self-heals (failure → probe → restart → recovery time).
- **Member 2** = how the app is packaged.
- **Member 3** = how the cluster enforces healing.
- **Member 4** = how every release is tested and deployed.

Nimitha’s narrative doc: `docs/nimitha/TOPIC_FAILURE_DETECTION_AND_SELF_HEALING.md`

## Push order

1. Nimitha → **BREAK 1**
2. Member 2 → **BREAK 2**
3. Member 3 → **BREAK 3**
4. Member 4 → final integration

## Stash (shared laptop)

```bash
git stash list   # DEPLOYGUARD_MEMBER_2_4_PENDING
```