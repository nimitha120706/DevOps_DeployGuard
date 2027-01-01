# Slack integration — Nimitha (Member 1)

**Syllabus tool:** Slack — automated notifications for failure/recovery operations.

## What you implemented

When an examiner triggers **Simulate application failure**, CivicTrack calls `POST /simulate-failure`. If `SLACK_WEBHOOK_URL` is set, DeployGuard posts an alert to your team channel (Incoming Webhook).

| Item | Location |
|------|----------|
| Webhook client | `resilience/slack_notify.py` |
| Hook on simulate-failure | `resilience/routes.py` |
| Env vars | `.env.example` |

## Setup (free Slack workspace)

1. https://api.slack.com/apps → Create app → **Incoming Webhooks** → On.
2. Add webhook to channel `#deployguard-alerts`.
3. Export on the machine running the app:

   ```bat
   set SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
   set SLACK_CHANNEL=C0D1CTAV0SW
   ```

4. Trigger failure from the UI or:

   ```bat
   curl -X POST http://127.0.0.1:5000/simulate-failure
   ```

Response JSON includes `"slack_notification_sent": true` when delivery succeeds.

## Automated setup

| What | How |
|------|-----|
| Channel ID | Edit **`ci/defaults.env`** only (`SLACK_CHANNEL=C0D1CTAV0SW`) — Jenkins loads it after checkout |
| Jenkins pipeline alerts | Credential **`slack-token`** (Slack plugin); channel from `defaults.env` |
| Jenkins app alerts | Credential **`SLACK_WEBHOOK_URL`** — pipeline writes `.env.ci` before `docker compose` |
| GitHub Actions | Repo secret **`SLACK_WEBHOOK_URL`** → posts on every `main` push (workflow `.github/workflows/ci.yml`) |
| Local test | `.\scripts\Test-SlackNotify.ps1` or `SLACK_WEBHOOK_URL=... python scripts/test_slack.py` |

## Viva line

*"Slack gives operators immediate visibility when the app enters a failed state, before Kubernetes finishes the automated restart."*