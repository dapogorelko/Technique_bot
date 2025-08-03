#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import logging
import os
import asyncio
import datetime
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    CallbackContext,
)
import nest_asyncio

# ========== НАСТРОЙКА ЛОГГИНГА ==========
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
# Уменьшаем уровень логов для библиотек
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)

# ========== НАСТРОЙКА БОТА ==========
load_dotenv()  # Загружаем переменные из .env
TOKEN = os.getenv("TOKEN")  # Получаем токен бота

# Хранилище планов пользователей
user_plans = {}

# ========== КОМАНДЫ БОТА ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    welcome_text = (
        "Привет! Я бот для планирования дня.\n"
        "Отправь команду /план и свой мини-чеклист на завтра.\n"
        "Формат: /план Задача 1; Задача 2; Задача 3"
    )
    await update.message.reply_text(welcome_text)

async def plan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /план"""
    user_id = update.effective_user.id
    text = " ".join(context.args)
    
    if not text:
        help_text = (
            "Напиши чеклист в формате:\n"
            "/план Купить молоко; Прочитать книгу; Тренировка"
        )
        await update.message.reply_text(help_text)
        return
    
    plan_items = [f"▢ {item.strip()}" for item in text.split(";") if item.strip()]
    user_plans[user_id] = plan_items
    await update.message.reply_text("План на завтра сохранён:\n" + "\n".join(plan_items))

# ========== ФОНОВЫЕ ЗАДАЧИ ==========
async def send_evening_checkin(app):
    """Ежедневная проверка в 21:00"""
    while True:
        now = datetime.datetime.now()
        if now.hour == 21 and now.minute == 0:
            for user_id, plan in user_plans.items():
                text = (
                    "Как прошёл день? Вот твой план:\n" + 
                    "\n".join(plan) + 
                    "\n\nОтметь, что удалось 🙂"
                )
                try:
                    await app.bot.send_message(chat_id=user_id, text=text)
                except Exception as e:
                    logging.warning(f"Не удалось отправить сообщение {user_id}: {e}")
            await asyncio.sleep(60)  # Защита от дублирования
        await asyncio.sleep(30)  # Проверка каждые 30 секунд

# ========== ЗАПУСК БОТА ==========
async def main():
    """Основная функция запуска бота"""
    try:
        app = ApplicationBuilder().token(TOKEN).build()
        
        # Регистрируем обработчики команд
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("plan", plan))
        
        # Запускаем фоновую задачу
        asyncio.create_task(send_evening_checkin(app))
        
        logging.info("Бот запущен и готов к работе!")
        await app.run_polling()
        
    except Exception as e:
        logging.error(f"Ошибка в работе бота: {e}", exc_info=True)

if __name__ == "__main__":
    nest_asyncio.apply()  # Для работы в Jupyter
    asyncio.run(main())

