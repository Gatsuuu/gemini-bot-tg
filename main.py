import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from google import genai

# 1. Загрузка переменных из .env
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
API_KEY = os.getenv("GEMINI_API_KEY")

# 2. Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s', 
    level=logging.INFO
)

# 3. Инициализация клиента Gemini
# Если ты создал ключ под США, он должен работать без лишних костылей
client = genai.Client(api_key=API_KEY)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.text:
        return

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        # Пробуем основную модель
        response = client.models.generate_content(
            model="gemini-2.0-flash", 
            contents=update.message.text
        )
        await update.message.reply_text(response.text)
        
    except Exception as e:
        if "429" in str(e):
            await update.message.reply_text("Слишком много вопросов! Подожди минуту, я передохну. ☕")
        else:
            logging.error(f"Ошибка: {e}")
            await update.message.reply_text("Я немного завис, попробуй еще раз через секунду.")

if __name__ == '__main__':
    if not TOKEN or not API_KEY:
        print("❌ ОШИБКА: Заполни .env файл!")
    else:
        print("🚀 Бот запущен с американским ключом! Проверяй Telegram...")
        app = ApplicationBuilder().token(TOKEN).build()
        app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
        app.run_polling()