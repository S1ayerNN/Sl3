"""MyAstro Telegram Bot entry point."""

import logging

from telegram.ext import ApplicationBuilder

from bot.config import bot_settings
from bot.handlers.horoscope import get_horoscope_handlers
from bot.handlers.start import get_registration_handler

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main():
    """Start the bot."""
    if not bot_settings.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN is not set!")
        return

    app = ApplicationBuilder().token(bot_settings.TELEGRAM_BOT_TOKEN).build()

    # Registration conversation handler (must be added first)
    app.add_handler(get_registration_handler())

    # Horoscope and menu handlers
    for handler in get_horoscope_handlers():
        app.add_handler(handler)

    logger.info("MyAstro Telegram Bot started")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
