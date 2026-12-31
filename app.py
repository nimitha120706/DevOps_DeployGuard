import os

from flask import Flask

from civictrack.routes import civictrack_bp
from config import Config
from models import db
from resilience.routes import resilience_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)

    with app.app_context():
        if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite:"):
            db_path = app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///", "")
            os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        db.create_all()

    app.register_blueprint(resilience_bp)
    app.register_blueprint(civictrack_bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)