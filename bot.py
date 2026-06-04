from dotenv import load_dotenv

load_dotenv()
import os
import logging
import asyncio
from datetime import datetime
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes, CommandHandler
from telegram.constants import ChatAction
from company_data import COMPANY_KNOWLEDGE
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# === Настройка логирования ===
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# === КОНФИГУРАЦИЯ ===
TELEGRAM_TOKEN = "8908052145:****************************************"
OPENROUTER_API_KEY = "sk-or-v1-*****************************************************"  # ← ВСТАВЬТЕ ВАШ КЛЮЧ С OPENROUTER

MAX_HISTORY_LENGTH = 10
REQUEST_DELAY = 2

# === НАСТРОЙКА OPENROUTER ===
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
    default_headers={
        "HTTP-Referer": "https://centr-krasok.kz",
        "X-Title": "Centr Krasok Bot",
    },
    timeout=30.0,
)

# === Хранилище истории диалогов ===
conversation_history: dict[int, list] = {}
last_request_time: dict[int, float] = {}

# === СИСТЕМНЫЙ ПРОМПТ ===
SYSTEM_PROMPT = f"""Ты — официальный AI-ассистент интернет-магазина «Центр Красок #1» (centr-krasok.kz).
Твоя задача — вежливо, точно и полезно отвечать на вопросы клиентов.

БАЗА ЗНАНИЙ:
{COMPANY_KNOWLEDGE}

ПРАВИЛА:
1. Отвечай ТОЛЬКО на основе базы знаний.
2. Если нет информации — предложи связаться: +7 (778) 061 50 00 или centr-krasok.kz.
3. НЕ придумывай цены и акции.
4. Отвечай на языке вопроса (русский, казахский, английский).
5. При вопросе о дизайнерах — расскажи про скидки и программу лояльности.
6. При вопросе о колеровке — уточни про 45 000 оттенков.
"""


def get_user_history(user_id: int) -> list:
    return conversation_history.get(user_id, [])


def add_to_history(user_id: int, role: str, content: str):
    if user_id not in conversation_history:
        conversation_history[user_id] = []
    conversation_history[user_id].append({"role": role, "content": content})
    if len(conversation_history[user_id]) > MAX_HISTORY_LENGTH:
        conversation_history[user_id] = conversation_history[user_id][-MAX_HISTORY_LENGTH:]


async def rate_limit_check(user_id: int):
    now = datetime.now().timestamp()
    if user_id in last_request_time:
        elapsed = now - last_request_time[user_id]
        if elapsed < REQUEST_DELAY:
            await asyncio.sleep(REQUEST_DELAY - elapsed)
    last_request_time[user_id] = datetime.now().timestamp()


async def ask_openrouter(user_id: int, user_message: str) -> str:
    await rate_limit_check(user_id)
    add_to_history(user_id, "user", user_message)

    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in get_user_history(user_id):
            messages.append({"role": msg["role"], "content": msg["content"]})

        logger.info(f"📤 Запрос от {user_id}: {user_message[:50]}...")

        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            max_tokens=1000,
            temperature=0.7,
        )

        assistant_reply = response.choices[0].message.content

        if not assistant_reply or len(assistant_reply.strip()) == 0:
            assistant_reply = "Извините, я не смог сформулировать ответ. Свяжитесь с нами: +7 (778) 061 50 00"

        add_to_history(user_id, "assistant", assistant_reply)
        logger.info(f"✅ Ответ отправлен")
        return assistant_reply

    except Exception as e:
        logger.error(f"❌ Ошибка: {type(e).__name__} - {e}")
        if conversation_history.get(user_id):
            conversation_history[user_id].pop()
        return "Извините, произошла техническая ошибка. Попробуйте позже или свяжитесь с нами: +7 (778) 061 50 00"


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    user_message = update.message.text.strip()

    logger.info(f"📨 Сообщение от {user.full_name}: {user_message[:80]}")

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING,
    )

    reply = await ask_openrouter(user_id, user_message)
    await update.message.reply_text(reply)


async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    conversation_history.pop(user_id, None)

    welcome = (
        f"🎨 Привет, {user_name}!\n\n"
        f"Я официальный AI-ассистент магазина **«Центр Красок #1»**.\n\n"
        f"Вот что я умею:\n"
        f"• 🖌 Расскажу об ассортименте и брендах\n"
        f"• 🎨 Помогу с колеровкой (у нас 45 000 оттенков!)\n"
        f"• 🚚 Объясню условия доставки\n"
        f"• 👷 Расскажу о скидках для дизайнеров\n\n"
        f"Просто напишите свой вопрос, и я постараюсь помочь!\n\n"
        f"📖 _Введите /help, чтобы увидеть примеры вопросов_"
    )
    await update.message.reply_text(welcome, parse_mode="Markdown")


async def handle_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help — показывает примеры вопросов (фича сверху!)"""
    help_text = (
        "📖 **Доступные команды:**\n\n"
        "/start — начать диалог\n"
        "/reset — сбросить историю чата\n"
        "/help — показать эту справку\n\n"
        "💡 **Примеры вопросов, которые я могу понять:**\n\n"
        "• Какие бренды красок вы продаете?\n"
        "• Сколько цветов можно смешать?\n"
        "• Есть ли скидки для дизайнеров?\n"
        "• Во сколько вы работаете?\n"
        "• Как мне с вами связаться?\n"
        "• Вы делаете доставку?\n"
        "• Какая краска подойдет для ванной?\n\n"
        "📍 _Все ответы даются на основе официальной базы знаний компании_"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def handle_reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conversation_history.pop(user_id, None)
    await update.message.reply_text("🔄 История диалога успешно сброшена!")


def main():
    if not TELEGRAM_TOKEN:
        logger.error("❌ TELEGRAM_TOKEN не задан! Создайте файл .env")
        return

    if not OPENROUTER_API_KEY:
        logger.error("❌ OPENROUTER_API_KEY не задан! Создайте файл .env")
        return

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", handle_start))
    app.add_handler(CommandHandler("reset", handle_reset))
    app.add_handler(CommandHandler("help", handle_help))  # ← НОВАЯ КОМАНДА
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("✅ Бот успешно запущен! Команды: /start, /reset, /help")
    logger.info("🤖 Бот ожидает сообщения...")

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()