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

## 4. Slack (class demo — 30 seconds)

GitHub blocks committing webhooks. On **each laptop / Jenkins agent**, run **once**:

```powershell
$env:SLACK_WEBHOOK_URL = "paste your hooks.slack.com URL here"
powershell -ExecutionPolicy Bypass -File scripts/setup-class-env.ps1
```

Creates gitignored `.env` + `ci/defaults.env.local`. Channel ID stays **`C0D1CTAV0SW`** in `ci/defaults.env`.

- **Jenkins:** start/success/fail → `scripts/slack-post.py` (no Slack plugin).
- **Docker:** `docker compose up` reads `.env`.
- **Test:** `python scripts/slack-post.py good "hello"`

## 5. Kubernetes (PSP laptop)

```powershell
.\scripts\Start-DeployGuard.ps1
```

http://localhost:30080