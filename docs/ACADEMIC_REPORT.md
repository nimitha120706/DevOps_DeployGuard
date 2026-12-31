# DeployGuard 2.0 — academic report (template)

**Course:** BCSDOL507 DevOps Laboratory  
**Section:** D  
**Project:** Intelligent Application Resilience and Self-Healing Deployment Platform  

---

## Abstract

One paragraph: CivicTrack as workload; automated failure via `/health`; Kubernetes restarts; CI/CD validates each release.

## 1. Problem statement

Brittle deployments, silent failures, manual recovery, untested releases.

## 2. Objectives

- Detect failures with HTTP probes  
- Self-heal via orchestrator restarts  
- Persist citizen data across restarts  
- Automate build, quality gates, and deployment  

## 3. Existing system vs proposed

Summarize `docs/LEGACY_ASSESSMENT.md`.

## 4. Requirements

**Functional:** complaint CRUD, dashboard, simulate failure, Slack optional.  
**Non-functional:** rolling updates, health checks, reproducible containers, pipeline gates.

## 5. Architecture

Insert mermaid from `README.md`; describe Flask layers (`civictrack`, `resilience`).

## 6. Technology stack

Flask, SQLAlchemy, Gunicorn, Docker, PostgreSQL/SQLite, Kubernetes/Helm, Jenkins, SonarQube, Postman, Selenium, Slack.

## 7. Methodology

Git flow per member → integration on `main` → demo per `docs/DEMO_PLAN.md`.

## 8. Per-tool explanation (four members)

| Member | Topic | Files |
|--------|-------|-------|
| 1 | Failure detection & Slack | `resilience/` |
| 2 | Containerization | `Dockerfile`, compose |
| 3 | Kubernetes | `helm/deployguard/` |
| 4 | CI/CD | `Jenkinsfile`, tests |

## 9. Test cases and results

Paste pytest / Newman / Selenium output from laptop runs. **Do not claim pass if not run.**

## 10. Advantages and limitations

Advantages: observable healing, persistent data, automated gates.  
Limitations: simulated failure (not real chaos), college Jenkins dependencies.

## 11. Future work

Real metrics (Prometheus), Terraform for cluster, HPA, staging environment.

## 12. Conclusion

DeployGuard demonstrates end-to-end DevOps resilience practices aligned with syllabus experiments.

## References

- Kubernetes documentation — liveness and readiness probes  
- Docker documentation — image best practices  
- Course lab manual BCSDOL507  