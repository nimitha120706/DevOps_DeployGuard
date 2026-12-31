# Test results (code-ready phase)

Record **when** and **where** you ran each command. Do not claim laptop/Docker results until executed on your machine.

## pytest (automated in cloud agent — 2026-12-31)

```text
9 passed in ~0.4s
```

Tests cover: health, complaint CRUD, validation, simulate-failure, resilience contract, **DB persistence across app restart** (`tests/test_persistence.py`).

Command:

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Newman (Postman) — run locally

```bash
docker compose up -d --build --wait
scripts/wait-for-health.sh http://127.0.0.1:5000
newman run postman/DeployGuard.postman_collection.json --env-var baseUrl=http://127.0.0.1:5000 --bail
docker compose down -v
```

Collection includes: GET/POST/PUT/DELETE complaints, probes, optional failure simulation.

## Selenium + Maven — run locally

```bash
cd selenium-tests
mvn -Dtest.baseUrl=http://127.0.0.1:5000 test
```

Includes UI smoke tests and HTTP `/health` + `/ready` checks (`HealthApiSmokeTest`).

## Paste your run output below (team)

| Runner | Date | Result |
|--------|------|--------|
| | | |