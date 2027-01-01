# DeployGuard — runbook (make it work)

## 1. Local (laptop)

```bash
git clone https://github.com/nimitha120706/DevOps_DeployGuard.git
cd DevOps_DeployGuard
cp .env.example .env
docker compose up --build
```

| URL | What |
|-----|------|
| http://127.0.0.1:5000/ | Project landing |
| http://127.0.0.1:5000/civictrack | Complaints app |
| http://127.0.0.1:5000/login | Dashboard login (`civictrack-demo` / `DeployGuard@2025`) |

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## 2. Jenkins (Windows agent)

- Job loads `Jenkinsfile` from GitHub.
- **Port 5002:** use `docker compose -f docker-compose.yml -f docker-compose.jenkins.yml up`.
- Build parameters (defaults): Selenium **on**; Docker Hub / Sonar / K8s **off** until configured.

Credentials (when ready):

| ID | Purpose |
|----|---------|
| `DOCKERHUB_CREDENTIALS` | Docker Hub push |
| `CIVICTRACK_DEMO_LOGIN` | Selenium (optional — defaults work) |
| `slack-token` | Slack Notifications plugin (Jenkins) |
| Channel ID | `C0D1CTAV0SW` (`SLACK_CHANNEL` in Jenkins + `.env`) |
| SonarCloud | Sonar scanner |

## 3. If home page is blank / 500

Ensure `templates/landing.html` exists (route `/` requires it). Pull latest `main`.

## 4. One-time Slack automation (then it runs itself)

1. **GitHub** → repo **Settings → Secrets → Actions** → add `SLACK_WEBHOOK_URL` (incoming webhook).
2. **Jenkins** → **Credentials** → add secret text `SLACK_WEBHOOK_URL` (same URL) and `slack-token` (Slack bot for `slackSend`).
3. Invite the Slack app to channel **`C0D1CTAV0SW`**.
4. Change channel later: edit **`ci/defaults.env`** only (`SLACK_CHANNEL=...`).

After that:

- Every **Jenkins** build posts start/success/fail to `SLACK_CHANNEL`.
- **Compose in Jenkins** gets webhook via `.env.ci` — simulate-failure can alert Slack during Newman.
- Every **push to `main`** runs GitHub Actions pytest + Slack notify (if secret set).
- Local test: `.\scripts\Test-SlackNotify.ps1`

## 5. Kubernetes (PSP laptop)

```powershell
.\scripts\Start-DeployGuard.ps1
```

http://localhost:30080