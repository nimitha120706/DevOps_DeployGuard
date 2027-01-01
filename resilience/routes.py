from flask import Blueprint, current_app, jsonify, request

from models import Complaint, db
from resilience import state
from resilience.slack_notify import notify_simulated_failure

resilience_bp = Blueprint("resilience", __name__)

K8S_PROBE_CONTRACT = {
    "liveness": {
        "path": "/health",
        "purpose": "Detect hung or unhealthy process; failed checks restart the container",
        "success_http": 200,
        "failure_http": 503,
    },
    "readiness": {
        "path": "/ready",
        "purpose": "Detect when the pod should receive traffic (includes DB connectivity)",
        "success_http": 200,
        "failure_http": 503,
    },
}


@resilience_bp.before_app_request
def block_traffic_when_failed():
    if request.path in (
        "/health",
        "/ready",
        "/api/resilience",
        "/api/status",
        "/simulate-failure",
        "/",
        "/civictrack",
        "/login",
        "/logout",
    ):
        return None
    if state.is_failure_active():
        return (
            jsonify(
                {
                    "status": "unavailable",
                    "message": "CivicTrack unavailable — simulated failure for DeployGuard demo",
                }
            ),
            503,
        )


@resilience_bp.route("/health")
def health():
    if state.is_failure_active():
        return jsonify({"status": "unhealthy", "reason": "simulated_failure"}), 503
    return jsonify(
        {
            "status": "healthy",
            "version": current_app.config["APP_VERSION"],
            "probe": "liveness",
        }
    ), 200


@resilience_bp.route("/ready")
def ready():
    if state.is_failure_active():
        return jsonify({"status": "not_ready", "reason": "simulated_failure"}), 503
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception as exc:
        return jsonify({"status": "not_ready", "reason": str(exc)}), 503
    return jsonify({"status": "ready", "probe": "readiness"}), 200


@resilience_bp.route("/api/resilience")
def resilience_contract():
    """DeployGuard core topic: document how the app cooperates with Kubernetes self-healing."""
    snap = state.snapshot()
    return jsonify(
        {
            "project": "DeployGuard 2.0",
            "member_topic": "Automated Failure Detection & Self-Healing Application Layer",
            "workload": "CivicTrack (sample app under test)",
            "kubernetes_behavior": [
                "User triggers POST /simulate-failure",
                "Liveness probe on /health starts failing",
                "Kubelet kills and restarts the container",
                "New process clears failure flag; probes succeed again",
                "Persistent data survives via database volume",
            ],
            "probe_contract": K8S_PROBE_CONTRACT,
            **snap,
        }
    ), 200


@resilience_bp.route("/api/status")
def system_status():
    snap = state.snapshot()
    return jsonify(
        {
            "application": "CivicTrack",
            "platform": "DeployGuard",
            "version": current_app.config["APP_VERSION"],
            "healthy": not snap["simulated_failure_active"],
            "complaints_total": Complaint.query.count(),
            "kubernetes_role": "self-healing target workload",
            **snap,
        }
    ), 200


@resilience_bp.route("/simulate-failure", methods=["POST", "DELETE"])
def simulate_failure():
    if request.method == "DELETE":
        state.clear_after_restart()
        return jsonify({"status": "failure_cleared"}), 200
    if not current_app.config["DEMO_ENABLED"]:
        return jsonify({"message": "Failure simulation is disabled"}), 403
    triggered = state.trigger_simulated_failure()
    triggered_iso = triggered.isoformat()
    slack_sent = notify_simulated_failure(triggered_iso)
    return jsonify(
        {
            "status": "failure_triggered",
            "message": "Liveness checks will fail until Kubernetes restarts this container",
            "failure_triggered_at": triggered_iso,
            "slack_notification_sent": slack_sent,
        }
    ), 202