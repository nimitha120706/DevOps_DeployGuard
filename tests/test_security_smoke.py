"""Lightweight security / abuse smoke checks (class demo — not a full pentest)."""

import os

import pytest

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ.pop("SLACK_WEBHOOK_URL", None)
os.environ["DEMO_ENABLED"] = "true"
os.environ["DEMO_LOGIN_USER"] = "civictrack-demo"
os.environ["DEMO_LOGIN_PASSWORD"] = "DeployGuard@2025"

from app import app, db  # noqa: E402
from models import Complaint  # noqa: E402


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_dashboard_requires_login(client):
    assert client.get("/dashboard").status_code == 302
    assert "/login" in client.get("/dashboard").headers.get("Location", "")


def test_sql_injection_in_name_does_not_break_list(client):
    payload = {"name": "'; DROP TABLE complaints;--", "category": "Streetlights", "description": "test"}
    r = client.post("/api/complaints", json=payload)
    assert r.status_code == 201
    assert Complaint.query.count() == 1
    assert client.get("/api/complaints").status_code == 200


def test_oversized_name_rejected(client):
    r = client.post(
        "/api/complaints",
        json={"name": "x" * 200, "category": "Streetlights", "description": "ok"},
    )
    assert r.status_code == 400


def test_simulate_failure_is_post_only(client):
    assert client.get("/simulate-failure").status_code == 405