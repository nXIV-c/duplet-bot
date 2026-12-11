"""User-facing texts for the bot (Russian). The code itself stays in English."""

from pathlib import Path

GREETING = "Тебя сюда никто не звал. Но раз уж ты здесь: бросить монету или вытянуть печенье?"

COIN_YES = [
    "Да. Но я тебе этого не говорил.",
    "Да. Не благодари, я всё равно не люблю, когда благодарят.",
]

COIN_NO = [
    "Нет. Монета не обсуждает.",
    "Нет. Зато теперь ясно, чего тебе на самом деле хотелось.",
]

COIN_EDGE = "Монета встала на ребро. Такое бывает раз на сто бросков. Решай без меня."

DAILY_LIMIT = "Одно предсказание в сутки. Жадность в подворотне не в почёте. Возвращайся завтра."


def _load_lines(filename):
    """Read non-empty lines from a text file that lies next to this module."""
    path = Path(__file__).with_name(filename)
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# One fortune per line. Add new ones to fortunes_ru.txt, no quotes needed.
FORTUNES = _load_lines("fortunes_ru.txt")

BUTTON_COIN = "🪙 Подбросить"
FLIPPING = "Монета в воздухе…"

BUTTON_COOKIE = "🥠 Печенье"
COOKIE_OPENING = "Печенье хрустит…"