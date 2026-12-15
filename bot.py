"""Telegram layer of the coin bot. Game logic is in coin.py, texts are in texts_ru.py."""

import hashlib
import html
import logging
import os
import random
import sys
import threading
import time
import traceback
from datetime import datetime
from zoneinfo import ZoneInfo

import telebot
from dotenv import load_dotenv
from telebot import apihelper, types

import coin
import texts_ru

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit("BOT_TOKEN is missing. Put it in the .env file.")


class SafeFormatter(logging.Formatter):
    """Replace the bot token with *** in every log line, including tracebacks."""

    def format(self, record):
        return super().format(record).replace(BOT_TOKEN, "***")


def hide_token_in_logs():
    """Install the safe formatter on the root logger and on the TeleBot logger.

    TeleBot has its own logger with its own handler. Without this, network
    error messages (which contain the request URL with the token) would be
    printed unmasked.
    """
    formatter = SafeFormatter("%(asctime)s %(levelname)s %(message)s")
    telebot_logger = logging.getLogger("TeleBot")
    if telebot_logger.handlers:
        telebot_logger.propagate = False  # do not print every error twice
    for logger in (logging.getLogger(), telebot_logger):
        for log_handler in logger.handlers:
            log_handler.setFormatter(formatter)


hide_token_in_logs()

def safe_excepthook(exc_type, exc_value, exc_traceback):
    """Print uncaught exceptions with the bot token replaced by ***.

    Python prints these itself, outside the logging system, and the text of a
    network error contains the request URL with the token.
    """
    report = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    sys.stderr.write(report.replace(BOT_TOKEN, "***"))


def safe_thread_excepthook(args):
    """Same as safe_excepthook, but for errors inside worker threads."""
    safe_excepthook(args.exc_type, args.exc_value, args.exc_traceback)


sys.excepthook = safe_excepthook
threading.excepthook = safe_thread_excepthook


def parse_allowed_ids(raw):
    """Turn '123, 456' into {123, 456}. Empty parts are ignored."""
    return {int(part) for part in raw.split(",") if part.strip()}


# Deny by default: only these Telegram user IDs may use the bot.
ALLOWED_USER_IDS = parse_allowed_ids(os.getenv("ALLOWED_USER_IDS", ""))
if not ALLOWED_USER_IDS:
    raise SystemExit("ALLOWED_USER_IDS is empty. Add at least your own ID to the .env file.")

# Optional reverse proxy (for example a Cloudflare Worker).
# The URL must contain the {0} and {1} placeholders.
api_url = os.getenv("TELEGRAM_API_URL")
if api_url:
    apihelper.API_URL = api_url

# Be patient with an unstable route to Telegram (the default is much shorter).
apihelper.CONNECT_TIMEOUT = 10

# A new "day" for the fortune starts at midnight in this time zone.
DAY_TIMEZONE = ZoneInfo("Europe/Moscow")

bot = telebot.TeleBot(BOT_TOKEN)

# user id -> date of the last fortune. Kept in memory only (lost on restart).
last_fortune_day = {}


def is_allowed(user_id):
    """Return True if this user may use the bot. Log everyone else."""
    allowed = user_id in ALLOWED_USER_IDS
    if not allowed:
        logging.warning("Blocked user id: %s", user_id)
    return allowed


def today():
    """Today's date as text, for example '2026-12-11'."""
    return datetime.now(DAY_TIMEZONE).date().isoformat()


def fortune_for(user_id, day):
    """Same user and same day always give the same fortune (no database needed)."""
    seed = f"{user_id}:{day}".encode("utf-8")
    number = int(hashlib.sha256(seed).hexdigest(), 16)
    return texts_ru.FORTUNES[number % len(texts_ru.FORTUNES)]


def main_keyboard():
    markup = types.InlineKeyboardMarkup()
    markup.row(
        types.InlineKeyboardButton(texts_ru.BUTTON_COIN, callback_data="coin"),
        types.InlineKeyboardButton(texts_ru.BUTTON_COOKIE, callback_data="cookie"),
    )
    return markup


def pick_text(result):
    """Turn the result of coin.flip() into a Russian reply."""
    if result == "edge":
        return texts_ru.COIN_EDGE
    if result == "yes":
        return random.choice(texts_ru.COIN_YES)
    return random.choice(texts_ru.COIN_NO)


@bot.message_handler(commands=["start"])
def handle_start(message):
    if not is_allowed(message.from_user.id):
        return
    bot.send_message(message.chat.id, texts_ru.GREETING, reply_markup=main_keyboard())


@bot.callback_query_handler(func=lambda call: call.data == "coin")
def handle_coin(call):
    if not is_allowed(call.from_user.id):
        return
    bot.answer_callback_query(call.id)
    chat_id = call.message.chat.id
    message_id = call.message.message_id
    bot.edit_message_text(texts_ru.FLIPPING, chat_id, message_id)
    time.sleep(1)
    bot.edit_message_text(
        pick_text(coin.flip()), chat_id, message_id, reply_markup=main_keyboard()
    )


@bot.callback_query_handler(func=lambda call: call.data == "cookie")
def handle_cookie(call):
    if not is_allowed(call.from_user.id):
        return
    bot.answer_callback_query(call.id)
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    day = today()
    already_had = last_fortune_day.get(user_id) == day
    if already_had:
        text = html.escape(texts_ru.DAILY_LIMIT, quote=False)
    else:
        fortune = html.escape(fortune_for(user_id, day), quote=False)
        # <tg-spoiler> hides the text until the user taps it.
        text = "🥠 <tg-spoiler>" + fortune + "</tg-spoiler>"
    # A new message, so the fortune stays in the chat and is not overwritten.
    sent = bot.send_message(chat_id, texts_ru.COOKIE_OPENING)
    time.sleep(1)
    bot.edit_message_text(
        text, chat_id, sent.message_id, parse_mode="HTML", reply_markup=main_keyboard()
    )
    # Mark the fortune as given only after the user actually received it.
    if not already_had:
        last_fortune_day[user_id] = day


def setup_commands():
    """Fill the command menu next to the input field (not critical if it fails)."""
    try:
        bot.set_my_commands([types.BotCommand("start", "Показать меню")])
    except Exception as error:
        logging.warning("Could not set the command menu: %s", error)


if __name__ == "__main__":
    setup_commands()
    logging.info("Bot is running. Press Ctrl+C to stop.")
    bot.infinity_polling()
