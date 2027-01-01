#!/usr/bin/env python3
"""Send a test DeployGuard Slack message (uses SLACK_WEBHOOK_URL + SLACK_CHANNEL from env or .env)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    load_dotenv(ROOT / "ci" / "defaults.env")
except ImportError:
    pass


def main() -> int:
    from resilience.slack_notify import notify_slack

    channel = os.getenv("SLACK_CHANNEL", "C0D1CTAV0SW")
    ok = notify_slack(
        f":white_check_mark: *DeployGuard Slack test*\n"
        f"Channel target: `{channel}`\n"
        "If you see this, webhook + channel override work."
    )
    print("slack_delivery_ok=" + str(ok))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())