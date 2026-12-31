"""In-process failure state for Kubernetes self-healing demonstrations."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from threading import Lock

_state_lock = Lock()


@dataclass
class FailureState:
    active: bool = False
    triggered_at: datetime | None = None
    restart_generation: int = 0


_failure = FailureState()


def is_failure_active() -> bool:
    with _state_lock:
        return _failure.active


def trigger_simulated_failure() -> datetime:
    with _state_lock:
        _failure.active = True
        _failure.triggered_at = datetime.now(timezone.utc)
        return _failure.triggered_at


def clear_after_restart() -> None:
    """Called when simulating a fresh process after kubelet restart."""
    with _state_lock:
        _failure.active = False
        _failure.triggered_at = None
        _failure.restart_generation += 1


def reset() -> None:
    """Test-only: clear simulated failure between pytest cases."""
    with _state_lock:
        _failure.active = False
        _failure.triggered_at = None


def snapshot() -> dict:
    with _state_lock:
        return {
            "simulated_failure_active": _failure.active,
            "failure_triggered_at": (
                _failure.triggered_at.isoformat() if _failure.triggered_at else None
            ),
            "restart_generation": _failure.restart_generation,
        }