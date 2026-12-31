import importlib
import os


def test_postgresql_url_uses_installed_psycopg2_driver(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://civictrack:civictrack@postgres:5432/civictrack",
    )

    config = importlib.import_module("config")
    importlib.reload(config)

    assert config.Config.SQLALCHEMY_DATABASE_URI == (
        "postgresql+psycopg2://civictrack:civictrack@postgres:5432/civictrack"
    )
