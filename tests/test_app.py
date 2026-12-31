import os
import tempfile

import pytest

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["DEMO_ENABLED"] = "true"

from app import app, db  # noqa: E402
from models import Complaint  # noqa: E402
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


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_create_and_list_complaint(client):
    response = client.post(
        "/api/complaints",
        json={
            "name": "Asha",
            "category": "Garbage",
            "description": "Overflowing bin near park",
        },
    )
    assert response.status_code == 201
    complaint_id = response.get_json()["id"]

    listed = client.get("/api/complaints")
    assert listed.status_code == 200
    assert any(c["id"] == complaint_id for c in listed.get_json())


def test_validation_error(client):
    response = client.post("/api/complaints", json={"name": "", "category": "Garbage"})
    assert response.status_code == 400


def test_update_and_delete(client):
    created = client.post(
        "/api/complaints",
        json={"name": "Ravi", "category": "Road Problems", "description": "Pothole"},
    ).get_json()

    updated = client.put(
        f"/api/complaints/{created['id']}",
        json={"status": "In Progress"},
    )
    assert updated.status_code == 200
    assert updated.get_json()["status"] == "In Progress"

    deleted = client.delete(f"/api/complaints/{created['id']}")
    assert deleted.status_code == 200


def test_simulate_failure_disables_health(client):
    response = client.post("/simulate-failure")
    assert response.status_code == 202
    health = client.get("/health")
    assert health.status_code == 503