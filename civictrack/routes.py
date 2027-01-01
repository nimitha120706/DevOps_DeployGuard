from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, redirect, render_template, request, session, url_for

from civictrack.auth import credentials_valid, login_required
from models import VALID_CATEGORIES, VALID_STATUSES, Complaint, db

civictrack_bp = Blueprint("civictrack", __name__)


@civictrack_bp.route("/")
def landing():
    return render_template(
        "landing.html",
        app_version=current_app.config["APP_VERSION"],
    )


@civictrack_bp.route("/civictrack")
def civictrack_home():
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
        demo_enabled=current_app.config["DEMO_ENABLED"],
        app_version=current_app.config["APP_VERSION"],
        categories=VALID_CATEGORIES,
        statuses=VALID_STATUSES,
    )


@civictrack_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("auth_user"):
        return redirect(url_for("civictrack.dashboard"))

    error = None
    username_error = None
    password_error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username:
            username_error = "Username is required."
        if not password:
            password_error = "Password is required."

        if username_error or password_error:
            return (
                render_template(
                    "login.html",
                    error=error,
                    username_error=username_error,
                    password_error=password_error,
                    username=username,
                    app_version=current_app.config["APP_VERSION"],
                ),
                400,
            )

        if credentials_valid(username, password):
            session.clear()
            session["auth_user"] = username
            target = request.args.get("next") or url_for("civictrack.dashboard")
            return redirect(target)

        error = "Invalid username or password."

    return render_template(
        "login.html",
        error=error,
        username_error=username_error,
        password_error=password_error,
        username=request.form.get("username", "") if request.method == "POST" else "",
        app_version=current_app.config["APP_VERSION"],
    )


@civictrack_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return redirect(url_for("civictrack.login"))


@civictrack_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        demo_enabled=current_app.config["DEMO_ENABLED"],
        app_version=current_app.config["APP_VERSION"],
        auth_user=session.get("auth_user"),
    )


@civictrack_bp.route("/complaint", methods=["POST"])
def submit_complaint_form():
    return _create_complaint_from_form()


@civictrack_bp.route("/api/complaints", methods=["GET"])
def list_complaints():
    status_filter = request.args.get("status")
    query = Complaint.query.order_by(Complaint.created_at.desc())
    if status_filter:
        if status_filter not in VALID_STATUSES:
            return jsonify({"message": "Invalid status filter"}), 400
        query = query.filter_by(status=status_filter)
    return jsonify([c.to_dict() for c in query.all()]), 200


@civictrack_bp.route("/api/complaints", methods=["POST"])
def create_complaint():
    data = request.get_json(silent=True) or {}
    return _create_complaint_json(data)


@civictrack_bp.route("/api/complaints/<int:complaint_id>", methods=["GET"])
def get_complaint(complaint_id):
    complaint = db.session.get(Complaint, complaint_id)
    if not complaint:
        return jsonify({"message": "Complaint not found"}), 404
    return jsonify(complaint.to_dict()), 200


@civictrack_bp.route("/api/complaints/<int:complaint_id>", methods=["PUT"])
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


@civictrack_bp.route("/api/complaints/<int:complaint_id>", methods=["DELETE"])
def delete_complaint(complaint_id):
    complaint = db.session.get(Complaint, complaint_id)
    if not complaint:
        return jsonify({"message": "Complaint not found"}), 404
    db.session.delete(complaint)
    db.session.commit()
    return jsonify({"message": "Complaint deleted"}), 200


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