"""Inline keyboards for the bot."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def feedback_keyboard(horoscope_id: str) -> InlineKeyboardMarkup:
    """Keyboard with like/dislike buttons for horoscope feedback."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "👍 Нравится", callback_data=f"feedback:like:{horoscope_id}"
                ),
                InlineKeyboardButton(
                    "👎 Не нравится",
                    callback_data=f"feedback:dislike:{horoscope_id}",
                ),
            ]
        ]
    )


def gender_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for gender selection during registration."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Мужской", callback_data="gender:male"),
                InlineKeyboardButton("Женский", callback_data="gender:female"),
            ],
            [
                InlineKeyboardButton("Другой", callback_data="gender:other"),
            ],
        ]
    )


def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main menu keyboard."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🔮 Получить гороскоп", callback_data="action:horoscope"
                ),
            ],
            [
                InlineKeyboardButton(
                    "📜 История", callback_data="action:history"
                ),
                InlineKeyboardButton(
                    "👤 Профиль", callback_data="action:profile"
                ),
            ],
        ]
    )
