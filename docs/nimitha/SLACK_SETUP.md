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
   set SLACK_CHANNEL=#deployguard-alerts
   ```

4. Trigger failure from the UI or:

   ```bat
   curl -X POST http://127.0.0.1:5000/simulate-failure
   ```

Response JSON includes `"slack_notification_sent": true` when delivery succeeds.

## Viva line

*"Slack gives operators immediate visibility when the app enters a failed state, before Kubernetes finishes the automated restart."*