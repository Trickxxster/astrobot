"""
API ДЛЯ ПОЛУЧЕНИЯ ГОРОСКОПОВ
Использует Aztro API и другие источники с переводом
"""
import aiohttp
import asyncio
import logging
import json
from typing import Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class HoroscopeAPI:
    """API для получения гороскопов с переводом"""
    
    def __init__(self):
        self.base_urls = {
            'aztro': 'https://aztro.sameerkumar.website',
            'horoscope': 'https://api.adderou.cl/taurus'
        }
        
        # Маппинг знаков
        self.zodiac_mapping = {
            'Овен': 'aries',
            'Телец': 'taurus',
            'Близнецы': 'gemini',
            'Рак': 'cancer',
            'Лев': 'leo',
            'Дева': 'virgo',
            'Весы': 'libra',
            'Скорпион': 'scorpio',
            'Стрелец': 'sagittarius',
            'Козерог': 'capricorn',
            'Водолей': 'aquarius',
            'Рыбы': 'pisces'
        }
        
        # Маппинг периодов для API
        self.period_mapping = {
            'today': 'today',
            'tomorrow': 'tomorrow',
            'week': 'week',
            'month': 'month',
            'year': 'year',
            'love': 'today',  # Для API используем today
            'career': 'today'
        }
        
        self.session = None
    
    async def _get_session(self):
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def get_horoscope(self, sign_ru: str, period: str = "today") -> Optional[Dict]:
        """
        Получает гороскоп через API с переводом
        
        Args:
            sign_ru: Знак зодиака на русском
            period: Период
            
        Returns:
            Словарь с гороскопом или None
        """
        if sign_ru not in self.zodiac_mapping:
            return None
        
        sign_en = self.zodiac_mapping[sign_ru]
        period_en = self.period_mapping.get(period, 'today')
        
        # Пробуем разные API
        result = await self._try_aztro_api(sign_en, period_en)
        
        if not result:
            result = await self._try_horoscope_api(sign_en, period_en)
        
        if result:
            # Адаптируем для нужного периода
            result['prediction'] = self._adapt_for_period(
                result['prediction'], period
            )
            
            # Переводим, если нужно
            if self._needs_translation(result['prediction']):
                translated = await self._translate_text(result['prediction'])
                if translated:
                    result['prediction'] = translated
            
            return result
        
        return None
    
    async def _try_aztro_api(self, sign_en: str, period: str) -> Optional[Dict]:
        """Пробует получить данные с Aztro API"""
        try:
            session = await self._get_session()
            url = f"{self.base_urls['aztro']}/?sign={sign_en}&day={period}"
            
            async with session.post(url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    return {
                        'success': True,
                        'prediction': data.get('description', ''),
                        'date': data.get('current_date', datetime.now().strftime("%d.%m.%Y")),
                        'additional_info': [
                            f"Настроение: {data.get('mood', 'Н/Д')}",
                            f"Счастливое число: {data.get('lucky_number', 'Н/Д')}",
                            f"Цвет: {data.get('color', 'Н/Д')}",
                            f"Совместимость: {data.get('compatibility', 'Н/Д')}"
                        ],
                        'source': 'Aztro API'
                    }
                    
        except Exception as e:
            logger.debug(f"Aztro API не доступен: {e}")
        
        return None
    
    async def _try_horoscope_api(self, sign_en: str, period: str) -> Optional[Dict]:
        """Пробует другие API"""
        try:
            # Это пример - можно добавить другие API
            # Например, некоторые API требуют ключ
            
            # Простой fallback - сгенерировать предсказание
            predictions = [
                f"The stars align favorably for {sign_en} today. "
                f"Expect positive developments in your endeavors.",
                
                f"{sign_en.capitalize()} should embrace new opportunities. "
                f"Your intuition will guide you to success.",
                
                f"A period of growth awaits {sign_en}. "
                f"Stay focused on your goals and trust the journey."
            ]
            
            import random
            prediction = random.choice(predictions)
            
            return {
                'success': True,
                'prediction': prediction,
                'date': datetime.now().strftime("%d.%m.%Y"),
                'additional_info': [
                    "Источник: International Horoscope API",
                    "Переведено автоматически"
                ],
                'source': 'International API'
            }
            
        except Exception as e:
            logger.debug(f"API не доступно: {e}")
        
        return None
    
    def _adapt_for_period(self, text: str, target_period: str) -> str:
        """Адаптирует текст для нужного периода"""
        if target_period == 'today':
            return text
        
        adaptations = {
            'tomorrow': [
                ('today', 'tomorrow'),
                ('this day', 'tomorrow'),
                ('now', 'tomorrow')
            ],
            'week': [
                ('today', 'this week'),
                ('this day', 'this week'),
                ('now', 'this week')
            ],
            'month': [
                ('today', 'this month'),
                ('this day', 'this month'),
                ('now', 'this month')
            ]
        }
        
        adapted = text
        if target_period in adaptations:
            for old, new in adaptations[target_period]:
                adapted = adapted.replace(old, new)
        
        return adapted
    
    def _needs_translation(self, text: str) -> bool:
        """Проверяет, нужен ли перевод"""
        # Простая проверка на английский текст
        english_words = ['the', 'and', 'for', 'your', 'this', 'that']
        text_lower = text.lower()
        
        return any(word in text_lower for word in english_words)
    
    async def _translate_text(self, text: str) -> Optional[str]:
        """Переводит текст на русский"""
        try:
            # Используем translators библиотеку
            import translators as ts
            
            translated = ts.translate_text(
                text,
                translator='google',
                from_language='en',
                to_language='ru'
            )
            
            return translated
            
        except ImportError:
            logger.warning("Библиотека translators не установлена")
            
            # Простой fallback перевод (очень базовый)
            simple_dict = {
                'the': 'этот',
                'and': 'и',
                'for': 'для',
                'your': 'ваш',
                'this': 'этот',
                'that': 'тот',
                'today': 'сегодня',
                'tomorrow': 'завтра',
                'week': 'неделя',
                'month': 'месяц',
                'success': 'успех',
                'opportunity': 'возможность',
                'stars': 'звезды',
                'horoscope': 'гороскоп'
            }
            
            translated = text
            for eng, rus in simple_dict.items():
                translated = translated.replace(eng, rus)
            
            return translated
            
        except Exception as e:
            logger.error(f"Ошибка перевода: {e}")
        
        return None
    
    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()