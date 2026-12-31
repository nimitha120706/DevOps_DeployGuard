import os

import pytest

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["DEMO_ENABLED"] = "true"

from app import app, db  # noqa: E402
from resilience import state  # noqa: E402


@pytest.fixture
def client():
    app.config["TESTING"] = True
    state.reset()
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_resilience_contract_endpoint(client):
    response = client.get("/api/resilience")
    assert response.status_code == 200
    body = response.get_json()
    assert "probe_contract" in body
    assert body["probe_contract"]["liveness"]["path"] == "/health"
    assert "Self-Healing" in body["member_topic"]


def test_liveness_and_readiness_separate(client):
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 200


def test_simulate_failure_breaks_liveness_only_until_restart(client):
    assert client.post("/simulate-failure").status_code == 202
    assert client.get("/health").status_code == 503
    assert client.get("/ready").status_code == 503
    # /api/resilience still documents contract during outage
    assert client.get("/api/resilience").status_code == 200