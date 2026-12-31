# Legacy DeployGuard v1 — gaps fixed in 2.0

| v1 problem | 2.0 fix |
|------------|---------|
| Complaints only in memory | SQLAlchemy + SQLite/PostgreSQL |
| Hardcoded nginx pod IP | Kubernetes Service (NodePort 30080) |
| Jenkins checked files only | Full `Jenkinsfile` pipeline stages |
| Missing Sonar/Postman/Selenium/Slack/Docker Hub | Added in repo layout + docs |
| No probe contract | `resilience/routes.py` + Helm probes |