"""Start command and registration flow."""

import hashlib
import hmac
import time as time_module

from telegram import Update
from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from bot.api_client import api
from bot.config import bot_settings
from bot.keyboards import gender_keyboard, main_menu_keyboard

# Conversation states
ASK_NAME, ASK_BIRTH_DATE, ASK_GENDER = range(3)

# Store temp registration data
REGISTRATION_DATA = "registration_data"
AUTH_TOKEN = "auth_token"


def _generate_telegram_auth_hash(telegram_id: int, first_name: str, auth_date: int) -> str:
    """Generate hash for internal Telegram bot auth (simplified for bot context)."""
    data_check_string = "\n".join(
        sorted(
            [
                f"auth_date={auth_date}",
                f"first_name={first_name}",
                f"id={telegram_id}",
            ]
        )
    )
    secret_key = hashlib.sha256(bot_settings.TELEGRAM_BOT_TOKEN.encode()).digest()
    return hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle /start command. Begin registration or show menu."""
    user = update.effective_user

    # Check if user already has a token (already registered)
    if context.user_data.get(AUTH_TOKEN):
        await update.message.reply_text(
            f"С возвращением, {user.first_name}! 🌟\n\n"
            "Что хочешь сделать?",
            reply_markup=main_menu_keyboard(),
        )
        return ConversationHandler.END

    # Try to authenticate existing user
    auth_date = int(time_module.time())
    auth_hash = _generate_telegram_auth_hash(user.id, user.first_name, auth_date)

    try:
        result = await api.auth_telegram(
            telegram_id=user.id,
            first_name=user.first_name,
            auth_date=auth_date,
            hash_value=auth_hash,
            last_name=user.last_name,
            username=user.username,
        )
        context.user_data[AUTH_TOKEN] = result["access_token"]
        await update.message.reply_text(
            f"С возвращением, {user.first_name}! 🌟\n\n"
            "Что хочешь сделать?",
            reply_markup=main_menu_keyboard(),
        )
        return ConversationHandler.END
    except Exception:
        pass  # User not registered yet, proceed with registration

    # Start registration
    await update.message.reply_text(
        "Привет! 🌟 Я MyAstro - твой персональный AI-астролог.\n\n"
        "Я создаю уникальные гороскопы специально для тебя, "
        "учитывая твои предпочтения.\n\n"
        "Давай познакомимся! Как тебя зовут?"
    )
    context.user_data[REGISTRATION_DATA] = {}
    return ASK_NAME


async def ask_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive user's name and ask for birth date."""
    name = update.message.text.strip()
    if len(name) < 2 or len(name) > 100:
        await update.message.reply_text(
            "Имя должно быть от 2 до 100 символов. Попробуй еще раз:"
        )
        return ASK_NAME

    context.user_data[REGISTRATION_DATA]["name"] = name
    await update.message.reply_text(
        f"Приятно познакомиться, {name}! ✨\n\n"
        "Теперь укажи дату рождения в формате ДД.ММ.ГГГГ\n"
        "Например: 15.03.1995"
    )
    return ASK_BIRTH_DATE


async def ask_birth_date(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive birth date and ask for gender."""
    text = update.message.text.strip()

    # Parse date
    try:
        parts = text.split(".")
        if len(parts) != 3:
            raise ValueError()
        day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
        # Validate ranges
        if not (1 <= month <= 12 and 1 <= day <= 31 and 1900 <= year <= 2025):
            raise ValueError()
        birth_date_iso = f"{year:04d}-{month:02d}-{day:02d}"
    except (ValueError, IndexError):
        await update.message.reply_text(
            "Не могу распознать дату. Используй формат ДД.ММ.ГГГГ\n"
            "Например: 15.03.1995"
        )
        return ASK_BIRTH_DATE

    context.user_data[REGISTRATION_DATA]["birth_date"] = birth_date_iso
    await update.message.reply_text(
        "Отлично! Укажи свой пол:", reply_markup=gender_keyboard()
    )
    return ASK_GENDER


async def ask_gender(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive gender selection and complete registration."""
    query = update.callback_query
    await query.answer()

    gender = query.data.split(":")[1]
    context.user_data[REGISTRATION_DATA]["gender"] = gender

    user = update.effective_user
    reg_data = context.user_data[REGISTRATION_DATA]

    # Register via API
    auth_date = int(time_module.time())
    auth_hash = _generate_telegram_auth_hash(user.id, user.first_name, auth_date)

    try:
        result = await api.auth_telegram(
            telegram_id=user.id,
            first_name=user.first_name,
            auth_date=auth_date,
            hash_value=auth_hash,
            last_name=user.last_name,
            username=user.username,
            registration_data=reg_data,
        )
        context.user_data[AUTH_TOKEN] = result["access_token"]

        await query.edit_message_text(
            f"Регистрация завершена! 🎉\n\n"
            f"Имя: {reg_data['name']}\n"
            f"Дата рождения: {reg_data['birth_date']}\n\n"
            "Теперь я могу создавать для тебя персональные гороскопы!\n"
            "Что хочешь сделать?",
            reply_markup=main_menu_keyboard(),
        )
    except Exception as e:
        await query.edit_message_text(
            f"Произошла ошибка при регистрации: {str(e)}\n"
            "Попробуй /start еще раз."
        )

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel the registration."""
    await update.message.reply_text("Регистрация отменена. Напиши /start чтобы начать заново.")
    context.user_data.pop(REGISTRATION_DATA, None)
    return ConversationHandler.END


def get_registration_handler() -> ConversationHandler:
    """Build the registration conversation handler."""
    return ConversationHandler(
        entry_points=[CommandHandler("start", start_command)],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_name)],
            ASK_BIRTH_DATE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, ask_birth_date)
            ],
            ASK_GENDER: [
                CallbackQueryHandler(ask_gender, pattern=r"^gender:")
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
