import os

import pytest

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["DEMO_LOGIN_USER"] = "civictrack-demo"
os.environ["DEMO_LOGIN_PASSWORD"] = "DeployGuard@2025"

from app import app, db  # noqa: E402
from resilience import state  # noqa: E402


@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["DEMO_LOGIN_USER"] = "civictrack-demo"
    app.config["DEMO_LOGIN_PASSWORD"] = "DeployGuard@2025"
    state.reset()
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_dashboard_redirects_to_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_valid_login_opens_dashboard(client):
    with client:
        login = client.post(
            "/login",
            data={"username": "civictrack-demo", "password": "DeployGuard@2025"},
            follow_redirects=False,
        )
        assert login.status_code == 302
        dash = client.get("/dashboard")
        assert dash.status_code == 200
        assert b"System status" in dash.data


def test_invalid_password_shows_error(client):
    response = client.post(
        "/login",
        data={"username": "civictrack-demo", "password": "wrong"},
    )
    assert response.status_code == 200
    assert b"Invalid username or password" in response.data


def test_empty_username_validation(client):
    response = client.post("/login", data={"username": "", "password": "DeployGuard@2025"})
    assert response.status_code == 400
    assert b"Username is required" in response.data


def test_logout_ends_session(client):
    client.post(
        "/login",
        data={"username": "civictrack-demo", "password": "DeployGuard@2025"},
    )
    out = client.post("/logout", follow_redirects=False)
    assert out.status_code == 302
    dash = client.get("/dashboard")
    assert dash.status_code == 302