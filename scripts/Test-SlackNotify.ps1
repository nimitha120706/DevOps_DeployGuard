# DeployGuard — one-command Slack test (Member 1)
# Usage: $env:SLACK_WEBHOOK_URL='https://hooks.slack.com/...'; .\scripts\Test-SlackNotify.ps1

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)

if (Test-Path '.env') { Get-Content '.env' | ForEach-Object {
    if ($_ -match '^\s*([^#=]+)=(.*)$') { Set-Item -Path "env:$($matches[1].Trim())" -Value $matches[2].Trim() }
}}

if (-not $env:SLACK_CHANNEL) {
    Get-Content 'ci/defaults.env' | ForEach-Object {
        if ($_ -match '^SLACK_CHANNEL=(.+)$') { $env:SLACK_CHANNEL = $matches[1].Trim() }
    }
}

python scripts/test_slack.py
exit $LASTEXITCODE