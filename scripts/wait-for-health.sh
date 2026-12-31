#!/usr/bin/env bash
# Wait until GET /health returns HTTP 200. Fails the script on timeout (for Jenkins).
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:5000}"
TRIES="${TRIES:-30}"
SLEEP_SEC="${SLEEP_SEC:-2}"

url="${BASE_URL%/}/health"
echo "Waiting for ${url} (max ${TRIES} attempts)..."

for ((i = 1; i <= TRIES; i++)); do
  code=$(curl -sS -o /tmp/deployguard-health.json -w "%{http_code}" "$url" || true)
  if [[ "$code" == "200" ]]; then
  # Minimal sanity check
  if grep -q '"healthy"' /tmp/deployguard-health.json 2>/dev/null; then
      echo "Health OK on attempt ${i}"
      cat /tmp/deployguard-health.json
      exit 0
    fi
  fi
  echo "Attempt ${i}/${TRIES}: HTTP ${code}"
  sleep "$SLEEP_SEC"
done

echo "ERROR: ${url} did not become healthy in time"
exit 1