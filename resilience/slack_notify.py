"""Optional Slack incoming-webhook notifications for resilience events (syllabus: Slack)."""

import json
import os
import urllib.error
import urllib.request


def notify_slack(text: str, *, username: str = "DeployGuard") -> bool:
    """
    Post a message when SLACK_WEBHOOK_URL is set.
    Returns True if delivered, False if skipped or failed (never raises).
    """
    webhook = os.getenv("SLACK_WEBHOOK_URL", "").strip()
    if not webhook:
        return False

    channel = os.getenv("SLACK_CHANNEL", "").strip()
    payload = {"text": text, "username": username}
    if channel:
        payload["channel"] = channel

    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        webhook,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return 200 <= response.status < 300
    except (urllib.error.URLError, TimeoutError):
        return False


def notify_simulated_failure(triggered_at_iso: str) -> bool:
    return notify_slack(
        ":red_circle: *DeployGuard — simulated application failure*\n"
        f"Liveness `/health` will fail. Kubernetes should restart the pod.\n"
        f"Triggered at: `{triggered_at_iso}`"
    )