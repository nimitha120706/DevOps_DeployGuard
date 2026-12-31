# BCSDOL507 syllabus mapping (Experiments 1–10)

| Syllabus tool | Where in DeployGuard 2.0 |
|---------------|---------------------------|
| Git / GitHub | `nimitha120706/DevOps_DeployGuard`, per-member commits |
| Jenkins | `Jenkinsfile` — checkout, test, Sonar, Newman, Docker, Helm, Selenium |
| Docker | `Dockerfile`, `.dockerignore`, `docker-compose.yml` |
| Docker Hub | Image `nimitha120706/deployguard-civictrack:2.0.0` (Jenkins push stage) |
| Kubernetes | `helm/deployguard/`, `k8s/namespace.yaml`, probes on `/health` `/ready` |
| SonarQube | `sonar-project.properties`, Jenkins Sonar stages |
| Postman / Newman | `postman/DeployGuard.postman_collection.json` |
| Selenium + Maven + Java | `selenium-tests/` |
| Slack | App: `resilience/slack_notify.py`; pipeline: Jenkins notify stage |
| Terraform | Optional note: `docs/TERRAFORM.md` (not required for grade) |
| Apache Tomcat | Not used (Flask + Gunicorn explained in report) |