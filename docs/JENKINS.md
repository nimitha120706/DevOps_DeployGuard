# Jenkins pipeline notes (Member 4)

## Agent OS

The `Jenkinsfile` uses **`sh`**, `docker`, `docker compose`, `python3`, and optional `helm` / `kubectl` / `mvn` / `sonar-scanner`. Use a **Linux** agent (VM, Docker cloud agent, or WSL2 node). For a pure Windows controller, add a Linux label in `agent { label 'linux' }` and run builds on a Linux worker.

## Credentials (Jenkins → Manage Credentials)

| Credential ID (default) | Type | Purpose |
|-------------------------|------|---------|
| `DOCKERHUB_CREDENTIALS` | Username/password | Docker Hub login; image `username/deployguard-civictrack:BUILD_NUMBER` |
| `SonarQube` | SonarQube server | Injects scanner env; **quality gate runs inside the same `withSonarQubeEnv` block** |
| `SLACK_WEBHOOK_URL` | Secret text | CivicTrack failure alerts (simulate-failure) |
| `slack-token` | Secret text | Slack Notifications plugin — Jenkins build start/success/fail |
| *(env)* `SLACK_CHANNEL` | — | Channel ID **`C0D1CTAV0SW`** (set in `Jenkinsfile` environment block) |

Pipeline **parameters** let you override credential ids without editing the Jenkinsfile.

## Stages that skip safely

- **Sonar** — skipped if `sonar-scanner` missing; analysis + gate only run inside `withSonarQubeEnv`.
- **Docker Hub** — skipped if credential id missing (`CredentialNotFoundException` caught).
- **Newman / Helm / Selenium** — skipped if `newman`, `helm`, or `mvn` not on PATH.

## Application availability for Selenium

1. Newman runs against Compose on host port **5002** (`docker-compose.jenkins.yml`).  
2. **Helm deploy** (if available) exposes NodePort **30080**.  
3. `scripts/resolve-e2e-url.sh` picks K8s if healthy, else Compose; starts Compose if nothing is up.  
4. **`post { always }`** runs `docker compose down -v`.

## HA profile

Build with parameter **`DEPLOY_HA_PROFILE=true`** to deploy `helm/deployguard/values-ha.yaml` (PostgreSQL + **2** replicas). Default pipeline uses single-replica SQLite PVC.

## Image consistency

After Docker Hub push, `reports/docker-image.txt` stores the full image name. Helm uses the same repository (strip tag) with `image.tag=${BUILD_NUMBER}`.