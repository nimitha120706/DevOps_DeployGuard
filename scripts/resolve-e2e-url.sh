#!/usr/bin/env bash
# Print base URL for Selenium/Newman follow-up tests and ensure the app is reachable.
# Prefers Kubernetes NodePort when healthy; otherwise starts Docker Compose.
set -euo pipefail

COMPOSE_URL="${COMPOSE_URL:-http://127.0.0.1:5000}"
K8S_NODEPORT_URL="${K8S_NODEPORT_URL:-http://127.0.0.1:30080}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
chmod +x scripts/wait-for-health.sh

try_url() {
  local base="$1"
  if scripts/wait-for-health.sh "$base" >/dev/null 2>&1; then
    echo "$base"
    return 0
  fi
  return 1
}

if command -v kubectl >/dev/null 2>&1 && try_url "$K8S_NODEPORT_URL"; then
  exit 0
fi

if try_url "$COMPOSE_URL"; then
  exit 0
fi

echo "Starting Docker Compose for E2E tests..." >&2
docker compose up -d --build --wait
try_url "$COMPOSE_URL"