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
    # Dashboard login (Selenium / faculty demo — override in .env, never commit real passwords)
    DEMO_LOGIN_USER = os.getenv("DEMO_LOGIN_USER", "civictrack-demo")
    DEMO_LOGIN_PASSWORD = os.getenv("DEMO_LOGIN_PASSWORD", "DeployGuard@2026")
