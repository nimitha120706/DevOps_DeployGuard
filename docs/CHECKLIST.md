# Verification checklist

Mark where you ran the step. Cloud agents may only run **pytest**; laptop/Docker Desktop/college Jenkins needed for the rest.

| Item | Command / action | Run in cloud agent? | Team status |
|------|------------------|---------------------|-------------|
| Unit tests | `pytest tests/ -v` | Yes | **9/9 passed** (see `docs/TEST_RESULTS.md`) |
| HA replicas | `Start-DeployGuard.ps1 -HaProfile` | No | PostgreSQL + 2 replicas |
| Rollback + health | `Rollback-DeployGuard.ps1` | No | Verifies `/health` after rollback |
| Docker Compose | `docker compose up --build` | No (no Docker here) | Laptop |
| Health curl | `curl http://127.0.0.1:5000/health` | After compose | Laptop |
| Helm install | `scripts/Start-DeployGuard.ps1` | No | Laptop + K8s |
| Simulate failure UI | Click button, poll recovery | After deploy | Demo |
| Newman | `newman run postman/...` | No | Laptop / Jenkins |
| Selenium | `mvn test` in `selenium-tests/` | No (needs Chrome) | Laptop / Jenkins |
| SonarQube | Jenkins Sonar stage | Needs Sonar server | College Jenkins |
| Docker Hub push | Jenkins with credentials | Needs creds | College Jenkins |
| Slack alert | Real webhook in `.env` | Optional | Team secret |