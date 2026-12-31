import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-in-production")
    _default_sqlite = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "data", "civictrack.db"
    )
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{_default_sqlite}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEMO_ENABLED = os.getenv("DEMO_ENABLED", "false").lower() == "true"
    APP_VERSION = os.getenv("APP_VERSION", "2.0.0")