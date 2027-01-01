#!/usr/bin/env python3
"""Post Jenkins/CLI Slack status via incoming webhook (reads ci/defaults.env + env)."""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_defaults() -> None:
    for name in ("ci/defaults.env", "ci/defaults.env.local", ".env"):
        path = ROOT / name
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            os.environ.setdefault(key.strip(), val.strip())


def main() -> int:
    _load_defaults()
    if len(sys.argv) < 3:
        print("usage: slack-post.py <color> <message|@file>", file=sys.stderr)
        return 2
    color, text = sys.argv[1], sys.argv[2]
    if text.startswith("@"):
        text = Path(text[1:]).read_text(encoding="utf-8").strip()
    webhook = os.getenv("SLACK_WEBHOOK_URL", "").strip()
    if not webhook:
        print("slack_skipped=no_webhook")
        return 0
    channel = os.getenv("SLACK_CHANNEL", "C0D1CTAV0SW").strip()
    payload = {
        "channel": channel,
        "username": "DeployGuard",
        "attachments": [{"color": color, "text": text}],
    }
    req = urllib.request.Request(
        webhook,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        ok = 200 <= resp.status < 300
    print("slack_ok=" + str(ok))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())