# Class demo: writes .env + ci/defaults.env.local (gitignored).
# Set webhook once: edit the line below OR set env SLACK_WEBHOOK_URL before running.
$ErrorActionPreference = 'Stop'
$SlackWebhook = if ($env:SLACK_WEBHOOK_URL) { $env:SLACK_WEBHOOK_URL } else { "PASTE_WEBHOOK_HERE" }
$SlackChannel = "C0D1CTAV0SW"
if ($SlackWebhook -eq "PASTE_WEBHOOK_HERE") {
    Write-Host "Set `$env:SLACK_WEBHOOK_URL or edit this script, then re-run."
    exit 1
}
$Root = Split-Path $PSScriptRoot -Parent
$content = "SLACK_WEBHOOK_URL=$SlackWebhook`nSLACK_CHANNEL=$SlackChannel`n"
Set-Content -Path (Join-Path $Root '.env') -Value $content -Encoding UTF8
Set-Content -Path (Join-Path $Root 'ci/defaults.env.local') -Value $content -Encoding UTF8
Write-Host "Wrote .env and ci/defaults.env.local"
python (Join-Path $Root 'scripts/slack-post.py') good "DeployGuard class env configured"