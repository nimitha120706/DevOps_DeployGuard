# BREAK 1 — Nimitha (self-healing layer) done → Member 2 starts

## On `main` after Nimitha

- **Main DevOps theme:** failure detection, `/health` & `/ready`, `/api/resilience`, simulate-failure, recovery UI
- CivicTrack demo workload (complaints) to exercise persistence during pod restart
- See `docs/nimitha/TOPIC_FAILURE_DETECTION_AND_SELF_HEALING.md` for viva script

## Member 2 topic

**Containerization & reproducible runtime artifacts** — Docker only.

```bat
git pull origin main
git config user.name "Member 2 Name"
git config user.email "member2@bmsce.edu.in"
git stash pop
```

Commit: `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `.env.example` — then **STOP** (BREAK 2).