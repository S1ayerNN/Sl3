"""Horoscope generation and feedback handlers."""

from telegram import Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from bot.api_client import api
from bot.handlers.start import AUTH_TOKEN
from bot.keyboards import feedback_keyboard, main_menu_keyboard


def _require_auth(func):
    """Decorator to check if user is authenticated."""

    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        token = context.user_data.get(AUTH_TOKEN)
        if not token:
            text = "Ты еще не зарегистрирован. Напиши /start для начала."
            if update.callback_query:
                await update.callback_query.answer(text, show_alert=True)
            else:
                await update.message.reply_text(text)
            return
        return await func(update, context)

    return wrapper


@_require_auth
async def horoscope_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /horoscope command - generate daily horoscope."""
    token = context.user_data[AUTH_TOKEN]

    # Send loading message
    if update.callback_query:
        await update.callback_query.answer()
        msg = await update.callback_query.edit_message_text(
            "🔮 Звезды выстраиваются для тебя..."
        )
    else:
        msg = await update.message.reply_text("🔮 Звезды выстраиваются для тебя...")

    try:
        result = await api.generate_horoscope(token)
        horoscope_text = result["horoscope_text"]
        horoscope_id = result["id"]
        horoscope_date = result["horoscope_date"]
        model = result.get("ai_model_used", "")

        premium_badge = " ⭐" if "gpt-4o" == model else ""

        text = (
            f"🌟 Твой гороскоп на {horoscope_date}{premium_badge}\n\n"
            f"{horoscope_text}\n\n"
            "Оцени гороскоп:"
        )

        await msg.edit_text(text, reply_markup=feedback_keyboard(horoscope_id))

    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "limit" in error_msg.lower():
            await msg.edit_text(
                "⏳ Ты достиг лимита гороскопов на сегодня.\n"
                "Оформи подписку для увеличения лимита!\n\n"
                "Попробуй снова завтра.",
                reply_markup=main_menu_keyboard(),
            )
        else:
            await msg.edit_text(
                "Произошла ошибка при генерации гороскопа. "
                "Попробуй позже.",
                reply_markup=main_menu_keyboard(),
            )


@_require_auth
async def feedback_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle feedback button press."""
    query = update.callback_query
    await query.answer()

    token = context.user_data[AUTH_TOKEN]
    _, feedback_type, horoscope_id = query.data.split(":")

    try:
        await api.submit_feedback(token, horoscope_id, feedback_type)

        emoji = "👍" if feedback_type == "like" else "👎"
        # Keep original text, update keyboard
        original_text = query.message.text
        # Remove the "Оцени гороскоп:" line and add feedback confirmation
        text_lines = original_text.rsplit("\n", 1)[0]

        await query.edit_message_text(
            f"{text_lines}\n\n"
            f"{emoji} Спасибо за оценку! Учту при следующем гороскопе.",
            reply_markup=main_menu_keyboard(),
        )
    except Exception:
        await query.edit_message_text(
            query.message.text + "\n\n⚠️ Не удалось сохранить оценку.",
            reply_markup=main_menu_keyboard(),
        )


@_require_auth
async def history_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show horoscope history."""
    query = update.callback_query
    await query.answer()

    token = context.user_data[AUTH_TOKEN]

    try:
        result = await api.get_history(token)
        horoscopes = result.get("horoscopes", [])

        if not horoscopes:
            await query.edit_message_text(
                "📜 У тебя пока нет истории гороскопов.\n"
                "Сгенерируй первый!",
                reply_markup=main_menu_keyboard(),
            )
            return

        text_parts = ["📜 Последние гороскопы:\n"]
        for h in horoscopes:
            feedback_emoji = {"like": "👍", "dislike": "👎"}.get(
                h.get("feedback"), "—"
            )
            text_parts.append(
                f"\n📅 {h['horoscope_date']} {feedback_emoji}\n"
                f"{h['horoscope_text'][:150]}..."
            )

        await query.edit_message_text(
            "\n".join(text_parts),
            reply_markup=main_menu_keyboard(),
        )
    except Exception:
        await query.edit_message_text(
            "Не удалось загрузить историю.",
            reply_markup=main_menu_keyboard(),
        )


@_require_auth
async def profile_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show user profile."""
    query = update.callback_query
    await query.answer()

    token = context.user_data[AUTH_TOKEN]

    try:
        profile = await api.get_profile(token)
        completeness = await api.get_completeness(token)

        tier_text = "⭐ Premium" if profile.get("is_premium") else "Бесплатный"

        text = (
            f"👤 Твой профиль:\n\n"
            f"Имя: {profile['name']}\n"
            f"Знак: {profile['zodiac_sign']}\n"
            f"Дата рождения: {profile['birth_date']}\n"
            f"Тариф: {tier_text}\n"
            f"Заполненность: {profile['profile_completeness']}%\n"
        )

        if completeness.get("missing_fields"):
            text += f"\n💡 {completeness['hint_message']}"

        await query.edit_message_text(text, reply_markup=main_menu_keyboard())
    except Exception:
        await query.edit_message_text(
            "Не удалось загрузить профиль.",
            reply_markup=main_menu_keyboard(),
        )


def get_horoscope_handlers() -> list:
    """Return all horoscope-related handlers."""
    return [
        CommandHandler("horoscope", horoscope_command),
        CallbackQueryHandler(horoscope_command, pattern=r"^action:horoscope$"),
        CallbackQueryHandler(feedback_callback, pattern=r"^feedback:"),
        CallbackQueryHandler(history_callback, pattern=r"^action:history$"),
        CallbackQueryHandler(profile_callback, pattern=r"^action:profile$"),
    ]
