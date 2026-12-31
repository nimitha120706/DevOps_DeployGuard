"""Cross-worker failure state for Kubernetes self-healing demonstrations."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
from threading import Lock

_state_lock = Lock()
_state_file = Path(
    os.getenv(
        "DEMO_STATE_FILE",
        os.path.join(tempfile.gettempdir(), "deployguard-failure-state.json"),
    )
)


def _read_state() -> dict:
    try:
        data = json.loads(_state_file.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {
            "active": False,
            "triggered_at": None,
            "restart_generation": 0,
        }
    return {
        "active": bool(data.get("active", False)),
        "triggered_at": data.get("triggered_at"),
        "restart_generation": int(data.get("restart_generation", 0)),
    }


def _write_state(state: dict) -> None:
    _state_file.parent.mkdir(parents=True, exist_ok=True)
    temporary_file = _state_file.with_suffix(f"{_state_file.suffix}.tmp")
    temporary_file.write_text(json.dumps(state), encoding="utf-8")
    os.replace(temporary_file, _state_file)


def is_failure_active() -> bool:
    with _state_lock:
        return bool(_read_state()["active"])


def trigger_simulated_failure() -> datetime:
    with _state_lock:
        state = _read_state()
        state["active"] = True
        state["triggered_at"] = datetime.now(timezone.utc).isoformat()
        _write_state(state)
        return datetime.fromisoformat(state["triggered_at"])


def clear_after_restart() -> None:
    """Called when simulating a fresh process after kubelet restart."""
    with _state_lock:
        state = _read_state()
        state["active"] = False
        state["triggered_at"] = None
        state["restart_generation"] += 1
        _write_state(state)


def reset() -> None:
    """Test-only: clear simulated failure between pytest cases."""
    with _state_lock:
        state = _read_state()
        state["active"] = False
        state["triggered_at"] = None
        _write_state(state)


def snapshot() -> dict:
    with _state_lock:
        state = _read_state()
        return {
            "simulated_failure_active": state["active"],
            "failure_triggered_at": state["triggered_at"],
            "restart_generation": state["restart_generation"],
        }