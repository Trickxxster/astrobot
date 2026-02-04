"""
ГИБРИДНАЯ СИСТЕМА ГОРОСКОПОВ
Приоритет источников: Rambler → API → Локальная база
"""
import asyncio
import aiohttp
import json
import random
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os

logger = logging.getLogger(__name__)

class HoroscopeSystem:
    """Основная система получения гороскопов"""
    
    def __init__(self):
        self.sources = {}
        self.cache = {}
        self.stats = {
            'total_requests': 0,
            'sources': {},
            'start_time': datetime.now()
        }
        
        # Инициализация компонентов
        self._init_components()
        
        logger.info("✅ Гибридная система инициализирована")
    
    def _init_components(self):
        """Инициализирует все компоненты системы"""
        try:
            from .rambler_parser import RamblerParser
            self.sources['rambler'] = RamblerParser()
            self.stats['sources']['Rambler'] = {'count': 0, 'percentage': 0}
            logger.info("✅ Парсер Rambler загружен")
        except ImportError as e:
            logger.warning(f"❌ Не удалось загрузить парсер Rambler: {e}")
        
        try:
            from .horoscope_api import HoroscopeAPI
            self.sources['api'] = HoroscopeAPI()
            self.stats['sources']['API'] = {'count': 0, 'percentage': 0}
            logger.info("✅ API гороскопов загружено")
        except ImportError as e:
            logger.warning(f"❌ Не удалось загрузить API: {e}")
        
        try:
            from .local_db import LocalDatabase
            self.sources['local'] = LocalDatabase()
            self.stats['sources']['Локальная база'] = {'count': 0, 'percentage': 0}
            logger.info("✅ Локальная база загружена")
        except ImportError as e:
            logger.warning(f"❌ Не удалось загрузить локальную базу: {e}")
    
    async def get_horoscope(self, sign_ru: str, period: str = "today") -> Dict:
        """
        Получает гороскоп из лучшего доступного источника
        
        Args:
            sign_ru: Знак зодиака на русском
            period: Период (today, tomorrow, week, month, love, career)
        
        Returns:
            Словарь с гороскопом и метаданными
        """
        self.stats['total_requests'] += 1
        
        # Генерируем ключ кэша
        cache_key = f"{sign_ru}_{period}_{datetime.now().strftime('%Y-%m-%d')}"
        
        # Пробуем получить из кэша
        cached = self._get_from_cache(cache_key)
        if cached:
            logger.info(f"📦 Используем кэш для {sign_ru} ({period})")
            return cached
        
        logger.info(f"🔍 Запрашиваем гороскоп для {sign_ru} ({period})")
        
        result = None
        used_source = None
        
        # Пробуем источники в порядке приоритета
        if 'rambler' in self.sources:
            result = await self._try_source('rambler', sign_ru, period)
            if result and result.get('success'):
                used_source = 'Rambler'
        
        if not result and 'api' in self.sources:
            result = await self._try_source('api', sign_ru, period)
            if result and result.get('success'):
                used_source = 'API'
        
        if not result and 'local' in self.sources:
            result = await self._try_source('local', sign_ru, period)
            if result and result.get('success'):
                used_source = 'Локальная база'
        
        # Если все источники не сработали
        if not result:
            result = self._create_fallback(sign_ru, period)
            used_source = 'Фолбэк система'
        
        # Обновляем статистику
        if used_source and used_source in self.stats['sources']:
            self.stats['sources'][used_source]['count'] += 1
        
        # Обновляем проценты
        self._update_stats_percentages()
        
        # Добавляем метаданные
        result.update({
            'sign': sign_ru,
            'period': period,
            'source': used_source or 'Неизвестно',
            'is_online': used_source in ['Rambler', 'API'],
            'retrieved_at': datetime.now().strftime("%H:%M:%S"),
            'cache_key': cache_key
        })
        
        # Кэшируем результат
        self._save_to_cache(cache_key, result)
        
        return result
    
    async def _try_source(self, source_name: str, sign_ru: str, period: str) -> Optional[Dict]:
        """Пробует получить данные из указанного источника"""
        try:
            source = self.sources[source_name]
            
            if source_name == 'rambler':
                return await source.get_horoscope(sign_ru, period)
            elif source_name == 'api':
                return await source.get_horoscope(sign_ru, period)
            elif source_name == 'local':
                return source.get_horoscope(sign_ru, period)
                
        except Exception as e:
            logger.error(f"Ошибка в источнике {source_name}: {e}")
        
        return None
    
    def _get_from_cache(self, key: str) -> Optional[Dict]:
        """Получает данные из кэша"""
        if key in self.cache:
            entry = self.cache[key]
            # Проверяем не устарели ли данные (кэш на 12 часов)
            if datetime.now() - entry['timestamp'] < timedelta(hours=12):
                return entry['data']
        return None
    
    def _save_to_cache(self, key: str, data: Dict):
        """Сохраняет данные в кэш"""
        self.cache[key] = {
            'data': data,
            'timestamp': datetime.now()
        }
        # Ограничиваем размер кэша
        if len(self.cache) > 100:
            # Удаляем самые старые записи
            oldest_keys = sorted(self.cache.keys(), 
                               key=lambda k: self.cache[k]['timestamp'])[:20]
            for k in oldest_keys:
                del self.cache[k]
    
    def _create_fallback(self, sign_ru: str, period: str) -> Dict:
        """Создает фолбэк гороскоп"""
        period_names = {
            'today': 'сегодня',
            'tomorrow': 'завтра', 
            'week': 'эту неделю',
            'month': 'этот месяц',
            'love': 'в любви',
            'career': 'в карьере'
        }
        
        period_name = period_names.get(period, 'сегодня')
        
        predictions = [
            f"Для {sign_ru} {period_name} звезды сулят благоприятные возможности. "
            f"Верьте в свои силы и не упускайте шансы!",
            
            f"{sign_ru} может рассчитывать на успех {period_name}. "
            f"Ваша энергия и решительность помогут достичь целей.",
            
            f"Гороскоп предсказывает для {sign_ru} интересные события {period_name}. "
            f"Будьте открыты новому и доверяйте интуиции."
        ]
        
        return {
            'success': True,
            'prediction': random.choice(predictions),
            'date': datetime.now().strftime("%d.%m.%Y"),
            'additional_info': [
                f"Счастливое число: {random.randint(1, 9)}",
                f"Цвет дня: {random.choice(['синий', 'зеленый', 'золотой', 'серебряный'])}",
                f"Настроение: {random.choice(['оптимистичное', 'спокойное', 'энергичное'])}"
            ],
            'is_fallback': True
        }
    
    def _update_stats_percentages(self):
        """Обновляет процентное использование источников"""
        total_used = sum(s['count'] for s in self.stats['sources'].values())
        
        if total_used > 0:
            for source_name, data in self.stats['sources'].items():
                data['percentage'] = round(data['count'] / total_used * 100, 1)
    
    def get_stats(self) -> Dict:
        """Возвращает статистику системы"""
        uptime = datetime.now() - self.stats['start_time']
        hours = int(uptime.total_seconds() // 3600)
        minutes = int((uptime.total_seconds() % 3600) // 60)
        
        return {
            'total_requests': self.stats['total_requests'],
            'sources': self.stats['sources'],
            'uptime': f"{hours}ч {minutes}м",
            'cache_size': len(self.cache),
            'local_db_size': len(self.sources.get('local', {})) if 'local' in self.sources else 0,
            'available_sources': len(self.sources),
            'start_time': self.stats['start_time'].strftime("%d.%m.%Y %H:%M")
        }
    
    async def clear_cache(self):
        """Очищает кэш"""
        self.cache.clear()
        logger.info("✅ Кэш очищен")
    
    async def refresh_sources(self) -> bool:
        """Обновляет источники данных"""
        try:
            # Переинициализируем компоненты
            self._init_components()
            logger.info("✅ Источники обновлены")
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка обновления источников: {e}")
            return False

# Глобальный экземпляр системы
horoscope_system = HoroscopeSystem()