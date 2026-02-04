"""
ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
"""
import re
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

def clean_html(text: str) -> str:
    """Очищает текст от HTML тегов"""
    if not text:
        return ""
    
    # Убираем HTML теги
    clean = re.sub(r'<[^>]+>', ' ', text)
    
    # Заменяем HTML entities
    replacements = {
        '&nbsp;': ' ',
        '&mdash;': '—',
        '&ndash;': '–',
        '&laquo;': '«',
        '&raquo;': '»',
        '&quot;': '"',
        '&amp;': '&',
        '&#039;': "'",
        '&lt;': '<',
        '&gt;': '>'
    }
    
    for old, new in replacements.items():
        clean = clean.replace(old, new)
    
    # Убираем множественные пробелы
    clean = re.sub(r'\s+', ' ', clean).strip()
    
    return clean

def format_date(date_str: str = None, format_str: str = "%d.%m.%Y") -> str:
    """Форматирует дату"""
    if not date_str:
        return datetime.now().strftime(format_str)
    
    try:
        # Пробуем разные форматы дат
        for fmt in ["%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d", "%B %d, %Y"]:
            try:
                date_obj = datetime.strptime(date_str, fmt)
                return date_obj.strftime(format_str)
            except ValueError:
                continue
    except:
        pass
    
    return datetime.now().strftime(format_str)

def get_random_emoji() -> str:
    """Возвращает случайный эмодзи"""
    emojis = ['✨', '🌟', '⭐', '🪐', '☄️', '💫', '🌙', '☀️', '🌍', '🔭', '🌌']
    return random.choice(emojis)

def truncate_text(text: str, max_length: int = 2000) -> str:
    """Обрезает текст до максимальной длины"""
    if not text or len(text) <= max_length:
        return text
    
    # Обрезаем до последнего предложения перед максимальной длиной
    truncated = text[:max_length]
    
    # Ищем последнюю точку, восклицательный или вопросительный знак
    last_sentence_end = max(
        truncated.rfind('.'),
        truncated.rfind('!'),
        truncated.rfind('?'),
        truncated.rfind(';')
    )
    
    if last_sentence_end > max_length * 0.7:  # Если нашли в последней трети текста
        return truncated[:last_sentence_end + 1]
    
    return truncated + "..."

def generate_cache_key(sign: str, period: str, date: datetime = None) -> str:
    """Генерирует ключ для кэша"""
    if not date:
        date = datetime.now()
    
    date_str = date.strftime("%Y-%m-%d")
    return f"{sign.lower()}_{period}_{date_str}"

def parse_zodiac_sign(text: str) -> str:
    """Парсит знак зодиака из текста"""
    zodiac_signs = {
        'овен': 'Овен',
        'телец': 'Телец', 
        'близнецы': 'Близнецы',
        'рак': 'Рак',
        'лев': 'Лев',
        'дева': 'Дева',
        'весы': 'Весы',
        'скорпион': 'Скорпион',
        'стрелец': 'Стрелец',
        'козерог': 'Козерог',
        'водолей': 'Водолей',
        'рыбы': 'Рыбы',
        'aries': 'Овен',
        'taurus': 'Телец',
        'gemini': 'Близнецы',
        'cancer': 'Рак',
        'leo': 'Лев',
        'virgo': 'Дева',
        'libra': 'Весы',
        'scorpio': 'Скорпион',
        'sagittarius': 'Стрелец',
        'capricorn': 'Козерог',
        'aquarius': 'Водолей',
        'pisces': 'Рыбы'
    }
    
    text_lower = text.lower().strip()
    
    for key, value in zodiac_signs.items():
        if key in text_lower:
            return value
    
    # Попробуем частичное совпадение
    for sign in zodiac_signs.values():
        if sign.lower() in text_lower:
            return sign
    
    return None

def parse_period(text: str) -> str:
    """Парсит период из текста"""
    period_mapping = {
        'сегодня': 'today',
        'завтра': 'tomorrow',
        'неделя': 'week',
        'неделю': 'week',
        'месяц': 'month',
        'месяца': 'month',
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
    
    text_lower = text.lower().strip()
    
    for key, value in period_mapping.items():
        if key in text_lower:
            return value
    
    return 'today'

def format_horoscope_response(data: Dict[str, Any]) -> str:
    """Форматирует ответ с гороскопом в красивый текст"""
    if not data.get('success'):
        return "❌ Не удалось получить гороскоп."
    
    sign = data.get('sign', 'Неизвестно')
    prediction = data.get('prediction', 'Прогноз не найден.')
    date_str = data.get('date', '')
    source = data.get('source', 'Неизвестно')
    additional_info = data.get('additional_info', [])
    
    # Эмодзи для знаков
    zodiac_emojis = {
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
    
    emoji = zodiac_emojis.get(sign, '✨')
    
    # Форматируем ответ
    response = f"{emoji} *{sign}*\n"
    
    if date_str:
        response += f"📅 {date_str}\n"
    
    response += f"\n{prediction}\n"
    
    if additional_info:
        response += f"\n📊 *Дополнительно:*\n"
        for info in additional_info[:3]:  # Ограничиваем 3 пунктами
            response += f"• {info}\n"
    
    # Источник
    source_emoji = "🌐" if data.get('is_online', False) else "💾"
    response += f"\n{source_emoji} *Источник:* {source}"
    
    # Время получения
    if data.get('retrieved_at'):
        response += f"\n🕒 Получено: {data['retrieved_at']}"
    
    return response

def calculate_compatibility(sign1: str, sign2: str) -> str:
    """Рассчитывает совместимость знаков зодиака"""
    # Простая логика совместимости по стихиям
    elements = {
        'Овен': 'Огонь', 'Лев': 'Огонь', 'Стрелец': 'Огонь',
        'Телец': 'Земля', 'Дева': 'Земля', 'Козерог': 'Земля',
        'Близнецы': 'Воздух', 'Весы': 'Воздух', 'Водолей': 'Воздух',
        'Рак': 'Вода', 'Скорпион': 'Вода', 'Рыбы': 'Вода'
    }
    
    element1 = elements.get(sign1, '')
    element2 = elements.get(sign2, '')
    
    if not element1 or not element2:
        return "Совместимость: неизвестно"
    
    if element1 == element2:
        return f"Совместимость: отличная ({element1})"
    
    # Совместимые элементы
    compatible_pairs = [
        ('Огонь', 'Воздух'),
        ('Воздух', 'Огонь'),
        ('Земля', 'Вода'),
        ('Вода', 'Земля')
    ]
    
    if (element1, element2) in compatible_pairs:
        return f"Совместимость: хорошая ({element1} + {element2})"
    
    return f"Совместимость: нейтральная ({element1} + {element2})"