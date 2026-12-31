# BREAK 1 — Nimitha finished; Member 2 starts here

## What is on `main` now

- CivicTrack Flask application (persistence, REST API, UI, pytest)
- `docs/TEAM_DIVISION.md` (team split)

## What is NOT on `main` yet (Member 2)

- `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `.env.example`

## Member 2 — before you commit

```bat
cd <repo>
git pull origin main
git config user.name "YOUR FULL NAME"
git config user.email "your.college.email@bmsce.edu.in"
```

If files are missing locally, ask Nimitha for the stash or the project ZIP, then copy only **your** paths from `docs/TEAM_DIVISION.md`.

## Member 2 — suggested commits

1. `build: add Dockerfile and dockerignore for CivicTrack`
2. `chore: add docker-compose with PostgreSQL for local dev`
3. `docs: add .env.example for secrets and CI variables`

```bat
git add Dockerfile .dockerignore docker-compose.yml .env.example
git commit -m "build: add Dockerfile and docker-compose for CivicTrack"
git push origin main
```

## STOP

Do **not** commit `helm/`, `Jenkinsfile`, or `postman/` — those belong to Members 3 and 4.

When push succeeds, create `docs/HANDOFF_BREAK_2.md` or tell Member 3 to read `docs/TEAM_DIVISION.md`.