"""Telegram layer of the coin bot. Game logic is in coin.py, texts are in texts_ru.py."""

import os
import random
import time

import telebot
from dotenv import load_dotenv
from telebot import apihelper, types

import coin
import texts_ru

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit("BOT_TOKEN is missing. Put it in the .env file.")

# Optional reverse proxy (for example a Cloudflare Worker).
# The URL must contain the {0} and {1} placeholders.
api_url = os.getenv("TELEGRAM_API_URL")
if api_url:
    apihelper.API_URL = api_url

bot = telebot.TeleBot(BOT_TOKEN)


def main_keyboard():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(texts_ru.BUTTON_COIN, callback_data="coin"))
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
    bot.send_message(message.chat.id, texts_ru.GREETING, reply_markup=main_keyboard())


@bot.callback_query_handler(func=lambda call: call.data == "coin")
def handle_coin(call):
    bot.answer_callback_query(call.id)
    chat_id = call.message.chat.id
    message_id = call.message.message_id
    bot.edit_message_text(texts_ru.FLIPPING, chat_id, message_id)
    time.sleep(1)
    bot.edit_message_text(
        pick_text(coin.flip()), chat_id, message_id, reply_markup=main_keyboard()
    )


if __name__ == "__main__":
    print("Bot is running. Press Ctrl+C to stop.")
    bot.infinity_polling()