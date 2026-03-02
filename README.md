# Mysore Power Cut Monitor

Monitors news and social sources for power cut updates affecting specific areas in Mysore and sends Telegram alerts twice daily (8am and 8pm IST).

## Areas monitored
- VV Mohalla
- Vijayanagar 1st Stage
- Vijayanagar 2nd Stage
- Jayalakshmipuram
- Kalidasa Road
- Gokulam (any stage)

## Sources checked
- Star of Mysore (via Google News RSS)
- reddit.com/r/mysore
- Other Mysore media (via Google News RSS)
- X journalists (optional, requires API access)

## How it works
- Fetches latest items from each source
- Filters for power‑cut language and the target areas
- Uses Grok (optional) for classification and area matching
- Sends a Telegram message when relevant items are found
- Remembers seen items to avoid repeat alerts

## Local run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export TELEGRAM_BOT_TOKEN=...
export TELEGRAM_CHAT_ID=...
export GROK_API_KEY=...
export GROK_MODEL=...
# Optional
export GROK_BASE_URL=https://api.x.ai/v1
export X_BEARER_TOKEN=...
export X_HANDLES="handle1,handle2"

python -m src.main
```

## GitHub Actions schedule
The workflow runs at 08:00 and 20:00 IST. GitHub cron uses UTC, so these are scheduled as:
- `30 2 * * *` (08:00 IST)
- `30 14 * * *` (20:00 IST)

## GitHub Secrets
Set these secrets in your GitHub repo:
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`
- `GROK_API_KEY`
- `GROK_MODEL`
- `GROK_BASE_URL` (optional)
- `X_BEARER_TOKEN` (optional)
- `X_HANDLES` (optional, comma‑separated)

