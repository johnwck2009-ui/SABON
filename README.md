# SABON Football History Quiz

SABON is a self-contained Telegram quiz bot about football history. It asks multiple-choice questions about historic players, clubs, tournaments and memorable moments.

## Commands

- `/start` — Start the bot
- `/quiz` — Get a multiple-choice football history question
- `/score` — View your score for the current bot session
- `/help` — Show the command guide

## Requirements

- Python 3.10 or newer
- A Telegram bot token from [@BotFather](https://t.me/BotFather)

The quiz questions are stored directly in `bot.py`. The bot does not call an external football API, use OCR, or require a database.

## Run locally

```bash
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"
python bot.py
```

On Windows PowerShell:

```powershell
$env:TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"
python bot.py
```

## Deployment

Set `TELEGRAM_BOT_TOKEN` in your hosting provider's environment variables and use:

- Build command: `pip install -r requirements.txt`
- Start command: `python bot.py`

Scores are kept in memory for the running process and reset when the bot restarts. No user database is required.
