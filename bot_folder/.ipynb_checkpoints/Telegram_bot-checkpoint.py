#!/usr/bin/env python
# coding: utf-8

# In[1]:


get_ipython().system("jupyter nbconvert --to script 'Telegram_bot.ipynb' --output-dir='bot_folder'")


# In[ ]:


import logging
# Отключаем все INFO-логи от httpx и telegram
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
    CallbackContext,
)
import datetime
import asyncio

# Хранилище простейшее: словарь в памяти
user_plans = {}

# Твой токен от BotFather
TOKEN = "8223635928:AAGgCotq37GipZv_kEOdslDauTIqqb8hMyc"

# Включаем логирование
logging.basicConfig(level=logging.INFO)

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет. Отправь команду /план и свой мини-чеклист на завтра.")

# Команда /план
async def plan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("Напиши чеклист в формате:\n/план Купить молоко; Прочитать Лолиту; Тренировка")
        return
    plan_items = [f"▢ {item.strip()}" for item in text.split(";")]
    user_plans[user_id] = plan_items
    await update.message.reply_text("План на завтра сохранён:\n" + "\n".join(plan_items))

# Вечерняя проверка
async def send_evening_checkin(app):
    while True:
        now = datetime.datetime.now()
        if now.hour == 21 and now.minute == 0:
            for user_id, plan in user_plans.items():
                text = "Как прошёл день? Вот твой план:\n" + "\n".join(plan) + "\n\nОтметь, что удалось 🙂"
                try:
                    await app.bot.send_message(chat_id=user_id, text=text)
                except Exception as e:
                    logging.warning(f"Не удалось отправить сообщение {user_id}: {e}")
            await asyncio.sleep(60)  # ждём 1 мин, чтобы не дублировать
        await asyncio.sleep(30)  # проверяем каждые 30 сек

# Основной запуск
async def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("plan", plan))

    asyncio.create_task(send_evening_checkin(app))  # запускаем фоновую проверку

    await app.run_polling()

import nest_asyncio
nest_asyncio.apply()

await main()


# In[2]:


requirements = """
python-telegram-bot==20.3
nest-asyncio==1.5.8
httpx==0.25.2
python-dotenv==1.0.0
"""

with open("bot_folder/requirements.txt", "w") as f:
    f.write(requirements.strip())

