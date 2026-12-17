# Duplet

A small Telegram bot with a dark-alley personality. It flips a coin (yes/no) and hands out one "fortune cookie" prediction per day.
The bot talks in **Russian on purpose**: it was written as a gift for a Russian-speaking friend. The code, comments and this README are in English.

## Features

- **Coin flip** behind an inline button. A 1-in-100 chance that the coin lands on its edge.
- **Fortune of the day.** One prediction per person per day, hidden under a Telegram spoiler until tapped.
- **Allowlist (deny by default).** Only Telegram user IDs listed in `.env` can use the bot. Everyone else is ignored and logged.
- **No database.** The fortune is chosen from `user id + date` with a SHA-256 hash, so the same person gets the same fortune all day, even after a restart.
- **Texts are separate from code.** Replies are in `texts_ru.py`, fortunes are in `fortunes_ru.txt` (one per line).
- **Optional proxy** for the Telegram API (for example a Cloudflare Worker).

## Requirements

Python 3.10 or newer (developed on 3.12).

## Setup

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and fill in the values:

| Variable | Meaning |
| --- | --- |
| `BOT_TOKEN` | Token from @BotFather. Keep it secret. |
| `ALLOWED_USER_IDS` | Comma-separated Telegram user IDs (get yours from @userinfobot). |
| `TELEGRAM_API_URL` | Optional. Reverse proxy URL with `{0}` and `{1}` placeholders. |

Run the bot:

```
python3 bot.py
```

## Project structure

| File | Purpose |
| --- | --- |
| `coin.py` | Coin flip logic. No Telegram code, so it is easy to test. |
| `bot.py` | Telegram layer: buttons, allowlist, daily fortune. |
| `texts_ru.py` | Russian replies and button labels. |
| `fortunes_ru.txt` | Fortune texts, one per line. |

## Security notes

- The token lives only in `.env`, which is excluded by `.gitignore`.
- Unknown users get no reply, so they learn nothing about the bot. Their IDs are written to the log.
- User messages are not stored.

## Limitations

- The "one fortune per day" counter is kept in memory and resets when the bot restarts. The fortune itself stays the same, because it is derived from the user ID and the date.
- The start of a new day is calculated in the `Europe/Moscow` time zone (see `DAY_TIMEZONE` in `bot.py`).
- The bot uses long polling, so it must keep running to answer.
- Automated tests are not written yet.

## Security notes

- [Incident: bot token leaking through network error messages](https://github.com/nXIV-c/security-journal/blob/main/incident-bot-token-in-error-logs.md)

