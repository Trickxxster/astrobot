"""
🤖 АСТРОБОТ v2.0 - Бот гороскопов с кнопочным меню
Гибридная система: Rambler → API → Локальная база
"""
import os
import sys
import asyncio
import logging
from datetime import datetime

from telegram import (
    Update, 
    InlineKeyboardButton, 
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton
)
from telegram.ext import (
    Application, 
    CommandHandler, 
    CallbackQueryHandler,
    MessageHandler, 
    filters,
    ContextTypes
)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Добавляем текущую папку в путь
sys.path.insert(0, os.getcwd())

# Импортируем гибридную систему
try:
    from src.hybrid_api import HoroscopeSystem
    horoscope_system = HoroscopeSystem()
    logger.info("✅ Гибридная система загружена")
except ImportError as e:
    logger.error(f"❌ Ошибка загрузки системы: {e}")
    sys.exit(1)

# Знаки зодиака с эмодзи
ZODIAC_SIGNS = {
    'Овен': '♈',
    'Телец': '♉', 
    'Близнецы': '♊',
    'Рак': '♋',
    'Лев': '♌',
    'Дева': '♍',
    'Весы': '♎',
    'Скорпион': '♏',
    'Стрелец': '♐',
    'Козерог': '♑',
    'Водолей': '♒',
    'Рыбы': '♓'
}

# Периоды для гороскопов
PERIODS = {
    'today': {'ru': 'сегодня', 'emoji': '📅'},
    'tomorrow': {'ru': 'завтра', 'emoji': '⏭️'},
    'week': {'ru': 'неделю', 'emoji': '📆'},
    'month': {'ru': 'месяц', 'emoji': '📊'},
    'love': {'ru': 'любовный', 'emoji': '💖'},
    'career': {'ru': 'карьерный', 'emoji': '💼'}
}

# ============ КЛАВИАТУРЫ ============

def get_main_keyboard():
    """Основная клавиатура с кнопками"""
    keyboard = [
        [KeyboardButton("🔮 Получить гороскоп")],
        [KeyboardButton("📋 Выбрать знак")],
        [KeyboardButton("📊 Мои настройки")],
        [KeyboardButton("❓ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, input_field_placeholder="Выберите действие...")

def get_zodiac_keyboard(columns=3):
    """Клавиатура со знаками зодиака"""
    signs = list(ZODIAC_SIGNS.items())
    keyboard = []
    
    for i in range(0, len(signs), columns):
        row = []
        for sign, emoji in signs[i:i+columns]:
            row.append(InlineKeyboardButton(
                f"{emoji} {sign}", 
                callback_data=f"sign_{sign}"
            ))
        keyboard.append(row)
    
    # Кнопка назад
    keyboard.append([
        InlineKeyboardButton("⬅️ Назад", callback_data="back_to_main")
    ])
    
    return InlineKeyboardMarkup(keyboard)

def get_period_keyboard(sign: str):
    """Клавиатура с периодами для выбранного знака"""
    keyboard = []
    
    # Основные периоды
    for period_key, period_data in PERIODS.items():
        keyboard.append([
            InlineKeyboardButton(
                f"{period_data['emoji']} На {period_data['ru']}",
                callback_data=f"horoscope_{sign}_{period_key}"
            )
        ])
    
    # Специальные гороскопы
    keyboard.append([
        InlineKeyboardButton("💖 Любовный гороскоп", callback_data=f"horoscope_{sign}_love"),
        InlineKeyboardButton("💼 Карьерный гороскоп", callback_data=f"horoscope_{sign}_career")
    ])
    
    # Кнопки навигации
    keyboard.append([
        InlineKeyboardButton("⬅️ Выбрать другой знак", callback_data="choose_sign"),
        InlineKeyboardButton("🏠 В главное меню", callback_data="back_to_main")
    ])
    
    return InlineKeyboardMarkup(keyboard)

def get_settings_keyboard():
    """Клавиатура настроек"""
    keyboard = [
        [InlineKeyboardButton("📊 Статистика системы", callback_data="stats")],
        [InlineKeyboardButton("🧹 Очистить кэш", callback_data="clear_cache")],
        [InlineKeyboardButton("🔄 Обновить источники", callback_data="refresh_sources")],
        [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_main")]
    ]
    return InlineKeyboardMarkup(keyboard)

# ============ ОБРАБОТЧИКИ ============

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    
    welcome_text = f"""
✨ *Привет, {user.first_name}!* ✨

Я — *АстроБот v2.0*, ваш персональный помощник по гороскопам! 🪐

🌟 *Особенности:*
• 📡 Гибридная система (3 источника данных)
• 🔄 Автоматический перевод с английского
• 💾 Локальная база на случай отсутствия интернета
• ⚡ Быстрый ответ благодаря кэшированию

🎯 *Как пользоваться:*
1. Нажмите *«🔮 Получить гороскоп»*
2. Выберите свой знак зодиака
3. Выберите период (сегодня/завтра/неделя и т.д.)
4. Получите персонализированный прогноз!

📊 *Система использует:*
1. 🌐 *Rambler.ru* — актуальные гороскопы
2. 🔍 *Aztro API* — международный источник
3. 💾 *Локальная база* — гарантия работы 24/7
    """
    
    await update.message.reply_text(
        welcome_text,
        parse_mode='Markdown',
        reply_markup=get_main_keyboard()
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
🆘 *ПОМОЩЬ И ИНСТРУКЦИЯ*

*🎯 ОСНОВНЫЕ КНОПКИ:*
• *🔮 Получить гороскоп* — начать процесс выбора
• *📋 Выбрать знак* — сразу перейти к выбору знака
• *📊 Мои настройки* — статистика и настройки системы
• *❓ Помощь* — это сообщение

*📅 ДОСТУПНЫЕ ПЕРИОДЫ:*
• 📅 *Сегодня* — гороскоп на текущий день
• ⏭️ *Завтра* — прогноз на следующий день
• 📆 *Неделя* — общий прогноз на неделю
• 📊 *Месяц* — долгосрочный прогноз
• 💖 *Любовный* — прогноз для личной жизни
• 💼 *Карьерный* — профессиональный прогноз

*🔧 КОМАНДЫ ВРУЧНУЮ:*
• `/start` — начать диалог
• `/help` — помощь
• `/horo [знак]` — быстрый гороскоп на сегодня
• `/stats` — статистика системы

*💡 ПРИМЕРЫ:*
`/horo Рыбы` — гороскоп для Рыб на сегодня
`/horo Овен завтра` — гороскоп для Овна на завтра

*📞 ПОДДЕРЖКА:*
Если возникли проблемы — напишите разработчику.
    """
    
    await update.message.reply_text(
        help_text, 
        parse_mode='Markdown',
        reply_markup=get_main_keyboard()
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    text = update.message.text.strip()
    
    if text == "🔮 Получить гороскоп":
        await update.message.reply_text(
            "♈ *Выберите ваш знак зодиака:*",
            parse_mode='Markdown',
            reply_markup=get_zodiac_keyboard()
        )
    
    elif text == "📋 Выбрать знак":
        await update.message.reply_text(
            "♉ *Выберите знак зодиака:*",
            parse_mode='Markdown', 
            reply_markup=get_zodiac_keyboard()
        )
    
    elif text == "📊 Мои настройки":
        await update.message.reply_text(
            "⚙️ *Настройки системы:*",
            parse_mode='Markdown',
            reply_markup=get_settings_keyboard()
        )
    
    elif text == "❓ Помощь":
        await help_command(update, context)
    
    else:
        # Пробуем распознать запрос гороскопа в тексте
        if any(word in text.lower() for word in ['гороскоп', 'horoscope', 'знак', 'зодиак']):
            await update.message.reply_text(
                "Чтобы получить гороскоп, нажмите кнопку *«🔮 Получить гороскоп»* "
                "или используйте команду `/horo [знак]`",
                parse_mode='Markdown',
                reply_markup=get_main_keyboard()
            )
        else:
            await update.message.reply_text(
                "Используйте кнопки меню для навигации!",
                reply_markup=get_main_keyboard()
            )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на inline-кнопки"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "back_to_main":
        await query.edit_message_text(
            "🏠 *Главное меню:*",
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
    
    elif data == "choose_sign":
        await query.edit_message_text(
            "♈ *Выберите знак зодиака:*",
            parse_mode='Markdown',
            reply_markup=get_zodiac_keyboard()
        )
    
    elif data.startswith("sign_"):
        sign = data.replace("sign_", "")
        emoji = ZODIAC_SIGNS.get(sign, "✨")
        
        await query.edit_message_text(
            f"{emoji} *{sign}*\n\n"
            f"📅 *Выберите период для гороскопа:*",
            parse_mode='Markdown',
            reply_markup=get_period_keyboard(sign)
        )
    
    elif data.startswith("horoscope_"):
        # Формат: horoscope_Знак_период
        parts = data.split("_")
        if len(parts) >= 3:
            sign = parts[1]
            period = parts[2]
            
            await send_horoscope(query, sign, period)
    
    elif data == "stats":
        stats = horoscope_system.get_stats()
        
        stats_text = "📊 *СТАТИСТИКА СИСТЕМЫ*\n\n"
        
        stats_text += f"📈 Всего запросов: *{stats.get('total_requests', 0)}*\n"
        stats_text += f"🕒 Время работы: *{stats.get('uptime', 'Н/Д')}*\n\n"
        
        stats_text += "*📡 ИСПОЛЬЗОВАНИЕ ИСТОЧНИКОВ:*\n"
        for source, info in stats.get('sources', {}).items():
            count = info.get('count', 0)
            percentage = info.get('percentage', 0)
            stats_text += f"• {source}: {count} ({percentage}%)\n"
        
        stats_text += "\n*⚙️ СИСТЕМА:*\n"
        stats_text += f"• Кэш: {stats.get('cache_size', 0)} записей\n"
        stats_text += f"• Локальная база: {stats.get('local_db_size', 0)} прогнозов\n"
        stats_text += f"• Доступных источников: {stats.get('available_sources', 0)}"
        
        await query.edit_message_text(
            stats_text,
            parse_mode='Markdown',
            reply_markup=get_settings_keyboard()
        )
    
    elif data == "clear_cache":
        await horoscope_system.clear_cache()
        await query.edit_message_text(
            "✅ *Кэш успешно очищен!*",
            parse_mode='Markdown',
            reply_markup=get_settings_keyboard()
        )
    
    elif data == "refresh_sources":
        await query.edit_message_text(
            "🔄 *Обновление источников...*",
            parse_mode='Markdown'
        )
        success = await horoscope_system.refresh_sources()
        
        if success:
            await query.edit_message_text(
                "✅ *Источники успешно обновлены!*",
                parse_mode='Markdown',
                reply_markup=get_settings_keyboard()
            )
        else:
            await query.edit_message_text(
                "❌ *Не удалось обновить все источники.*\nПроверьте подключение к интернету.",
                parse_mode='Markdown',
                reply_markup=get_settings_keyboard()
            )

async def send_horoscope(query, sign: str, period: str):
    """Отправляет гороскоп пользователю"""
    emoji = ZODIAC_SIGNS.get(sign, "✨")
    period_name = PERIODS.get(period, {}).get('ru', period)
    
    # Сообщение о загрузке
    loading_msg = await query.edit_message_text(
        f"{emoji} *{sign}*\n"
        f"📅 Гороскоп на {period_name}\n\n"
        f"⏳ *Загружаю прогноз...*\n"
        f"_Это займет несколько секунд_",
        parse_mode='Markdown'
    )
    
    try:
        # Получаем гороскоп через гибридную систему
        result = await horoscope_system.get_horoscope(sign, period)
        
        if result.get('success'):
            # Форматируем ответ
            response = f"{emoji} *{sign}*\n"
            response += f"📅 {result.get('date', '')}\n"
            response += f"✨ *Гороскоп на {period_name}*\n\n"
            
            prediction = result.get('prediction', 'Прогноз не найден.')
            response += f"{prediction}\n\n"
            
            # Источник
            source = result.get('source', 'Неизвестно')
            source_emoji = "🌐" if result.get('is_online', False) else "💾"
            response += f"{source_emoji} *Источник:* {source}\n"
            
            # Дополнительная информация
            if result.get('additional_info'):
                response += "\n📊 *Дополнительно:*\n"
                for info in result['additional_info'][:3]:
                    response += f"• {info}\n"
            
            # Время получения
            if result.get('retrieved_at'):
                response += f"\n🕒 Получено: {result['retrieved_at']}"
            
            await loading_msg.edit_text(
                response,
                parse_mode='Markdown',
                reply_markup=get_period_keyboard(sign)
            )
            
        else:
            error = result.get('error', 'Неизвестная ошибка')
            await loading_msg.edit_text(
                f"❌ *Не удалось получить гороскоп*\n\n"
                f"Ошибка: {error}\n\n"
                f"Попробуйте выбрать другой период или знак.",
                parse_mode='Markdown',
                reply_markup=get_period_keyboard(sign)
            )
            
    except Exception as e:
        logger.error(f"Ошибка получения гороскопа: {e}")
        await loading_msg.edit_text(
            f"💥 *Произошла ошибка*\n\n"
            f"Система временно недоступна.\n"
            f"Попробуйте позже или выберите другой знак.",
            parse_mode='Markdown',
            reply_markup=get_period_keyboard(sign)
        )

async def quick_horoscope_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Быстрая команда /horo [знак] [период]"""
    args = context.args
    
    if not args:
        await update.message.reply_text(
            "📋 *Использование:* `/horo [знак] [период]`\n\n"
            "*Примеры:*\n"
            "• `/horo Рыбы` — на сегодня\n"
            "• `/horo Овен завтра` — на завтра\n"
            "• `/horo Лев неделя` — на неделю\n\n"
            "*Доступные знаки:* " + ", ".join(ZODIAC_SIGNS.keys()),
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
        return
    
    # Определяем знак и период
    sign_input = args[0].capitalize()
    period = "today"
    
    if len(args) > 1:
        period_input = args[1].lower()
        period_map = {
            'сегодня': 'today',
            'завтра': 'tomorrow', 
            'неделя': 'week',
            'месяц': 'month',
            'любовь': 'love',
            'любовный': 'love',
            'карьера': 'career',
            'карьерный': 'career',
            'today': 'today',
            'tomorrow': 'tomorrow',
            'week': 'week',
            'month': 'month',
            'love': 'love',
            'career': 'career'
        }
        period = period_map.get(period_input, 'today')
    
    # Проверяем знак
    if sign_input not in ZODIAC_SIGNS:
        await update.message.reply_text(
            f"❌ *Знак '{sign_input}' не найден.*\n\n"
            f"*Доступные знаки:*\n" + "\n".join([f"• {s}" for s in ZODIAC_SIGNS.keys()]),
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
        return
    
    # Создаем fake query для обработки
    class FakeQuery:
        def __init__(self, message):
            self.edit_message_text = message.reply_text
    
    fake_query = FakeQuery(update.message)
    await send_horoscope(fake_query, sign_input, period)

# ============ ЗАПУСК БОТА ============

def get_bot_token():
    """Получает токен бота"""
    # 1. Из .env файла
    if os.path.exists('.env'):
        try:
            with open('.env', 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip().startswith('BOT_TOKEN='):
                        return line.split('=', 1)[1].strip()
        except:
            pass
    
    # 2. Из переменной окружения
    token = os.environ.get('BOT_TOKEN')
    if token:
        return token
    
    # 3. Запрашиваем у пользователя
    print("❌ Токен бота не найден!")
    print("\n📋 Создайте файл .env с содержимым:")
    print("BOT_TOKEN=ваш_токен_от_botfather")
    print("\nИли введите токен прямо сейчас:")
    
    token = input("Токен: ").strip()
    if token:
        # Сохраняем в .env для будущих запусков
        with open('.env', 'w') as f:
            f.write(f"BOT_TOKEN={token}")
        return token
    
    sys.exit(1)

def main():
    """Основная функция запуска бота"""
    token = get_bot_token()
    
    print("="*70)
    print("🤖 АСТРОБОТ v2.0 - ЗАПУСК")
    print("="*70)
    print(f"Токен: {token[:15]}...")
    print(f"Версия python-telegram-bot: 22.6")
    print("="*70)
    
    # Создаем Application
    application = Application.builder().token(token).build()
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("horo", quick_horoscope_command))
    application.add_handler(CommandHandler("stats", 
        lambda u, c: handle_callback(u, c) if hasattr(u, 'callback_query') else None))
    
    # Обработчики кнопок
    application.add_handler(CallbackQueryHandler(handle_callback))
    
    # Обработчик текстовых сообщений (после команд)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # Запускаем бота
    print("\n✅ Бот запущен! Остановка: Ctrl+C")
    print("📱 Откройте Telegram и найдите вашего бота")
    print("💬 Начните с команды /start")
    print("="*70)
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")