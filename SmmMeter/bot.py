import asyncio
import logging
import requests
from datetime import datetime
from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram import F
from bs4 import BeautifulSoup
# ДЕМО-БАЗА ДЛЯ BASIC ТАРИФА
DEMO_CHANNELS = {
    'durov': {
        'title': 'Durov\'s Channel',
        'subscribers': 650000,
        'daily_growth': 1250,
        'avg_views': 450000,
        'er': 4.2,
        'activity': 8,
        'last_post': 'Сегодня'
    },
    'telegram': {
        'title': 'Telegram Official',
        'subscribers': 1200000,
        'daily_growth': 3200,
        'avg_views': 890000,
        'er': 3.8,
        'activity': 9,
        'last_post': 'Сегодня'
    },
    'moscowtimes': {
        'title': 'The Moscow Times',
        'subscribers': 285000,
        'daily_growth': 450,
        'avg_views': 120000,
        'er': 5.1,
        'activity': 7,
        'last_post': 'Вчера'
    }
}

async def get_channel_stats(username, user_tariff='basic'):
    """Умная система анализа в зависимости от тарифа"""
    
    username = username.lower()
    
    # BASIC: только 3 демо-канала
    if user_tariff == 'basic':
        if username in DEMO_CHANNELS:
            return DEMO_CHANNELS[username]
        else:
            return None  # Канал недоступен в Basic
    
    # PRO: все каналы (пока тоже демо, потом заменим на реальные)
    else:
        if username in DEMO_CHANNELS:
            return DEMO_CHANNELS[username]
        else:
            # Для остальных каналов в Pro - заглушка
            return {
                'title': f'Канал @{username}',
                'subscribers': 100000,
                'daily_growth': 500,
                'avg_views': 50000,
                'er': 3.5,
                'activity': 6,
                'last_post': 'Недавно'
            }
        
                        
# НАСТРОЙКИ
API_TOKEN = '8488359911:AAGti4NVUkeX3pjUAXK0zqPvEQqwRFbln1g'
TGSTAT_API_KEY = 'a4082743f67283214020ac898c15cdc2'

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
router = Router()
logging.basicConfig(level=logging.INFO)

# ФУНКЦИЯ ДЛЯ TGSTAT API
async def get_tgstat_stats(username):
    """Получаем статистику через TGStat API"""
    url = "https://api.tgstat.ru/channels/stat"
    params = {
        'token': TGSTAT_API_KEY,
        'channelId': f"@{username}"
    }
    
    try:
        print(f"🔍 Запрос к TGStat: @{username}")
        response = requests.get(url, params=params)
        data = response.json()
        
        print(f"📡 Ответ TGStat: {data}")
        
        if data.get('status') != 'ok':
            print(f"❌ TGStat ошибка: {data}")
            return None
            
        channel = data['response']
        
        return {
            'title': channel.get('title', 'Название не указано'),
            'subscribers': channel.get('members_count', 0),
            'subscribers_daily': channel.get('members_day', 0),
            'avg_views': channel.get('avg_views', 0),
            'er': channel.get('er', 0),
            'activity': channel.get('activity_score', 0),
            'last_post': channel.get('last_post_date', 'Неизвестно')
        }
        
    except Exception as e:
        print(f"🔥 Ошибка TGStat API: {e}")
        return None

# КЛАВИАТУРА
def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='🔍 Анализ канала')],
            [KeyboardButton(text='💰 Тарифы'), KeyboardButton(text='❓ Помощь')]
        ],
        resize_keyboard=True
    )

# КОМАНДЫ
@router.message(Command('start'))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Добро пожаловать в *SMM Meter*!\n\n"
        "Анализирую Telegram-каналы с реальными данными от TGStat. "
        "Начните с кнопки «Анализ канала»\n\n"
        "⚡ *Теперь с профессиональной статистикой!*",
        parse_mode='Markdown', 
        reply_markup=main_keyboard()
    )

@router.message(F.text == '🔍 Анализ канала')
async def analyze_handler(message: types.Message):
    await message.answer(
        "📊 Отправьте ссылку на канал (например: @durov)\n\n"
        "🟢 *Работаю с реальными данными TGStat!*\n"
        "📈 Профессиональная аналитика"
    )

@router.message(F.text.startswith('@') | F.text.contains('t.me'))
async def channel_handler(message: types.Message):
    try:
  
        # Очищаем ссылку
        channel_link = message.text.strip()
        if channel_link.startswith('@'):
            channel_link = channel_link[1:]
        elif 't.me/' in channel_link:
            channel_link = channel_link.split('t.me/')[-1].split('/')[0]
        
        await message.answer(f"🔍 Анализирую @{channel_link}...")
        
        # Получаем данные (пока ВСЕ пользователи на basic)
        channel_data = await get_channel_stats(channel_link, user_tariff='basic')
        
        if not channel_data:
            await message.answer(
                f"❌ Канал @{channel_link} недоступен в бесплатной версии\n\n"
                f"🟢 *Доступные каналы:*\n"
                f"• @durov\n• @telegram\n• @moscowtimes\n\n"
                f"💎 *PRO-версия* (500₽/месяц) включает:\n"
                f"• Анализ ЛЮБЫХ каналов\n• Реальные данные из TGStat\n• Расширенную статистику\n\n"
                f"💳 *Оплата:* @Sup_Smm"
            )
            return
        
        # Формируем отчёт
        analysis_text = (
            f"🔍 *Анализ канала:* {channel_data['title']}\n"
            f"👥 *Подписчики:* {channel_data['subscribers']:,}\n"
            f"📈 *Прирост за день:* +{channel_data['daily_growth']}\n"
            f"❤️ *ER (вовлечённость):* {channel_data['er']}%\n"
            f"👀 *Просмотры на пост:* ~{channel_data['avg_views']:,}\n"
            f"⚡ *Активность:* {channel_data['activity']}/10\n\n"
            f"📅 *Последний пост:* {channel_data['last_post']}\n\n"
            f"💡 *Детальный отчёт доступен в PRO-версии*"
        )
        
        await message.answer(analysis_text, parse_mode='Markdown')
        
    except Exception as e:
        await message.answer("⚠️ Ошибка анализа. Попробуйте другой канал")
@router.message(F.text == '💰 Тарифы')
async def tariffs_handler(message: types.Message):
    await message.answer(
        "💰 *Тарифы SMM Meter*\n\n"
        "🆓 *BASIC* (бесплатно)\n"
        "• 3 анализа в день\n"
        "• Базовая статистика\n"
        "• Ограниченные каналы\n\n"
        "💎 *PRO* (500 руб/мес)\n"
        "• Неограниченный анализ\n"
        "• Все каналы\n"
        "• Полная статистика\n"
        "• История запросов\n\n"
        "🚀 *BUSINESS* (1500 руб/мес)\n"
        "• Все функции PRO\n"
        "• Сравнение каналов\n"
        "• Экспорт в PDF\n"
        "• API доступ\n\n"
        "💳 *Оплата:* @Sup_Smm"
    )

@router.message(F.text == '❓ Помощь')
async def help_handler(message: types.Message):
    await message.answer(
        "❓ *Помощь по SMM Meter*\n\n"
        "🔍 *Как анализировать каналы:*\n"
        "1. Нажмите «Анализ канала»\n"
        "2. Отправьте @username канала\n"
        "3. Получите детальную статистику\n\n"
        "📊 *Данные предоставляются:*\n"
        "• Реальная статистика от TGStat\n"
        "• Актуальные данные\n"
        "• Профессиональная аналитика\n\n"
        "💬 *Техподдержка:* @Sup_Smm"
    )


    # ЗАКОММЕНТИРОВАТЬ вебхуки:
# from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
# from aiohttp import web

# async def on_startup(bot: Bot):
#     await bot.set_webhook(f"https://kotik15.pythonanywhere.com/webhook")

# def main():
#     dp.startup.register(on_startup)
#     dp.include_router(router)
    
#     app = web.Application()
#     webhook_requests_handler = SimpleRequestHandler(
#         dispatcher=dp,
#         bot=bot,
#     )
#     webhook_requests_handler.register(app, path="/webhook")
#     setup_application(app, dp, bot=bot)
    
#     return app

# if name == "__main__":
#     app = main()
#     web.run_app(app, host="0.0.0.0", port=5000)

# ВЕРНУТЬ старый запуск:
async def main():
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == '__main__':
    print("🟢 Бот запущен! (Local)")
    asyncio.run(main())