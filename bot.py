import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums import ParseMode
from config import BOT_TOKEN, WEBAPP_URL
from database import init_db, save_user, get_user
import datetime

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Команда /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user = message.from_user
    first_name = user.first_name or "Игрок"
    
    # Сохраняем пользователя в базу
    await save_user(
        user_id=user.id,
        username=user.username,
        first_name=first_name,
        last_name=user.last_name
    )
    
    # Создаем клавиатуру с WebApp кнопкой
    webapp_button = InlineKeyboardButton(
        text="🚀 Запустить Nova Clicker",
        web_app=WebAppInfo(url=WEBAPP_URL)
    )
    
    # Кнопка для перехода в канал (опционально)
    channel_button = InlineKeyboardButton(
        text="📢 Наш канал",
        url="https://t.me/your_channel"
    )
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[webapp_button], [channel_button]]
    )
    
    # Приветственное сообщение с эмодзи
    welcome_text = (
        f"✨ Привет, {first_name}!\n\n"
        f"👇 Нажми кнопку чтобы играть!\n\n"
        f"🎮 Nova Clicker — кликай букву N, зарабатывай NovaCoin, "
        f"участвуй в лотереях и становись лучшим!"
    )
    
    await message.answer(
        text=welcome_text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )

# Обработка данных из WebApp
@dp.message()
async def handle_webapp_data(message: types.Message):
    if message.web_app_data:
        # Получаем данные от мини-приложения
        data = message.web_app_data.data
        user_id = message.from_user.id
        
        # Здесь можно обработать данные (например, сохранение прогресса)
        # В data приходит JSON от tg.sendData()
        
        await message.answer(
            f"📊 Данные получены!\n"
            f"Ваш прогресс сохранен."
        )

# Запуск бота
async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())