"""Database survives a new application process (simulates container restart)."""

import os
import tempfile

import pytest

from app import create_app, db  # noqa: E402
from config import Config  # noqa: E402
from models import Complaint  # noqa: E402
from resilience import state  # noqa: E402


def _app_for_db_file(path: str):
    class DbConfig(Config):
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{path}"
        DEMO_ENABLED = True

    return create_app(DbConfig)


@pytest.fixture
def db_path():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    try:
        os.remove(path)
    except OSError:
        pass


def test_complaints_persist_across_app_restarts(db_path):
    state.reset()
    app1 = _app_for_db_file(db_path)
    with app1.app_context():
        db.create_all()
        db.session.add(
            Complaint(
                name="Persistence Test",
                category="Water Supply",
                description="Should survive restart",
            )
        )
        db.session.commit()
        assert Complaint.query.count() == 1

    state.reset()
    app2 = _app_for_db_file(db_path)
    with app2.app_context():
        db.create_all()
        assert Complaint.query.count() == 1
        row = Complaint.query.first()
        assert row.name == "Persistence Test"
        assert row.category == "Water Supply"