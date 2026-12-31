import os
import threading
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request

from config import Config
from models import VALID_CATEGORIES, VALID_STATUSES, Complaint, db

application_failed = False
failure_triggered_at = None
state_lock = threading.Lock()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)

    with app.app_context():
        if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite:"):
            db_path = app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///", "")
            os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        db.create_all()

    register_routes(app)
    return app


def register_routes(app):
    @app.before_request
    def check_application():
        if request.path in ("/health", "/ready"):
            return None
        if application_failed:
            return (
                jsonify(
                    {
                        "status": "unavailable",
                        "message": "CivicTrack is unavailable (simulated failure)",
                    }
                ),
                503,
            )

    @app.route("/")
    def home():
        complaints = Complaint.query.order_by(Complaint.created_at.desc()).limit(50).all()
        stats = {
            "total": Complaint.query.count(),
            "open": Complaint.query.filter_by(status="Open").count(),
            "in_progress": Complaint.query.filter_by(status="In Progress").count(),
            "resolved": Complaint.query.filter_by(status="Resolved").count(),
        }
        return render_template(
            "index.html",
            complaints=complaints,
            stats=stats,
            demo_enabled=app.config["DEMO_ENABLED"],
            app_version=app.config["APP_VERSION"],
            categories=VALID_CATEGORIES,
            statuses=VALID_STATUSES,
        )

    @app.route("/dashboard")
    def dashboard():
        return render_template(
            "dashboard.html",
            demo_enabled=app.config["DEMO_ENABLED"],
            app_version=app.config["APP_VERSION"],
        )

    @app.route("/complaint", methods=["POST"])
    def submit_complaint_form():
        return _create_complaint_from_form()

    @app.route("/api/complaints", methods=["GET"])
    def list_complaints():
        status_filter = request.args.get("status")
        query = Complaint.query.order_by(Complaint.created_at.desc())
        if status_filter:
            if status_filter not in VALID_STATUSES:
                return jsonify({"message": "Invalid status filter"}), 400
            query = query.filter_by(status=status_filter)
        return jsonify([c.to_dict() for c in query.all()]), 200

    @app.route("/api/complaints", methods=["POST"])
    def create_complaint():
        data = request.get_json(silent=True) or {}
        return _create_complaint_json(data)

    @app.route("/api/complaints/<int:complaint_id>", methods=["GET"])
    def get_complaint(complaint_id):
        complaint = db.session.get(Complaint, complaint_id)
        if not complaint:
            return jsonify({"message": "Complaint not found"}), 404
        return jsonify(complaint.to_dict()), 200

    @app.route("/api/complaints/<int:complaint_id>", methods=["PUT"])
    def update_complaint(complaint_id):
        complaint = db.session.get(Complaint, complaint_id)
        if not complaint:
            return jsonify({"message": "Complaint not found"}), 404

        data = request.get_json(silent=True) or {}
        if "status" in data:
            status = str(data["status"]).strip()
            if status not in VALID_STATUSES:
                return jsonify({"message": "Invalid status"}), 400
            complaint.status = status
        if "description" in data:
            description = str(data["description"]).strip()
            if not description:
                return jsonify({"message": "Description cannot be empty"}), 400
            complaint.description = description
        complaint.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return jsonify(complaint.to_dict()), 200

    @app.route("/api/complaints/<int:complaint_id>", methods=["DELETE"])
    def delete_complaint(complaint_id):
        complaint = db.session.get(Complaint, complaint_id)
        if not complaint:
            return jsonify({"message": "Complaint not found"}), 404
        db.session.delete(complaint)
        db.session.commit()
        return jsonify({"message": "Complaint deleted"}), 200

    @app.route("/health")
    def health():
        global application_failed
        if application_failed:
            return jsonify({"status": "unhealthy", "reason": "simulated_failure"}), 503
        return jsonify({"status": "healthy", "version": app.config["APP_VERSION"]}), 200

    @app.route("/ready")
    def ready():
        global application_failed
        if application_failed:
            return jsonify({"status": "not_ready", "reason": "simulated_failure"}), 503
        try:
            db.session.execute(db.text("SELECT 1"))
        except Exception as exc:
            return jsonify({"status": "not_ready", "reason": str(exc)}), 503
        return jsonify({"status": "ready"}), 200

    @app.route("/api/status")
    def system_status():
        global application_failed, failure_triggered_at
        with state_lock:
            failed = application_failed
            triggered = failure_triggered_at.isoformat() if failure_triggered_at else None
        return jsonify(
            {
                "application": "CivicTrack",
                "platform": "DeployGuard",
                "version": app.config["APP_VERSION"],
                "healthy": not failed,
                "simulated_failure": failed,
                "failure_triggered_at": triggered,
                "complaints_total": Complaint.query.count(),
                "kubernetes_role": "self-healing target workload",
            }
        ), 200

    @app.route("/simulate-failure", methods=["POST"])
    def simulate_failure():
        global application_failed, failure_triggered_at
        if not app.config["DEMO_ENABLED"]:
            return jsonify({"message": "Failure simulation is disabled"}), 403
        with state_lock:
            application_failed = True
            failure_triggered_at = datetime.now(timezone.utc)
        return jsonify(
            {
                "status": "failure_triggered",
                "message": "Application failure simulated; liveness probe will fail",
            }
        ), 202


def _create_complaint_from_form():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    err = _validate_complaint_fields(name, category, description)
    if err:
        return jsonify({"message": err}), 400
    complaint = Complaint(name=name, category=category, description=description)
    db.session.add(complaint)
    db.session.commit()
    return jsonify({"message": "Complaint submitted successfully!", "id": complaint.id}), 201


def _create_complaint_json(data):
    name = str(data.get("name", "")).strip()
    category = str(data.get("category", "")).strip()
    description = str(data.get("description", "")).strip()
    err = _validate_complaint_fields(name, category, description)
    if err:
        return jsonify({"message": err}), 400
    complaint = Complaint(name=name, category=category, description=description)
    db.session.add(complaint)
    db.session.commit()
    return jsonify(complaint.to_dict()), 201


def _validate_complaint_fields(name, category, description):
    if not name or len(name) > 120:
        return "Name is required (max 120 characters)"
    if category not in VALID_CATEGORIES:
        return "Invalid or missing category"
    if not description or len(description) > 5000:
        return "Description is required (max 5000 characters)"
    return None


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)