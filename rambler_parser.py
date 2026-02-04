"""
ПАРСЕР ГОРОСКОПОВ С RAMBLER.RU
"""
import aiohttp
import asyncio
import logging
from typing import Dict, Optional
from bs4 import BeautifulSoup
import re
from datetime import datetime

logger = logging.getLogger(__name__)

class RamblerParser:
    """Парсер гороскопов с horoscopes.rambler.ru"""
    
    def __init__(self):
        self.base_url = "https://horoscopes.rambler.ru"
        
        # Маппинг знаков на английские названия для URL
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
        
        # Маппинг периодов
        self.period_mapping = {
            'today': 'today',
            'tomorrow': 'tomorrow',
            'week': 'week',
            'month': 'month',
            'year': 'year'
        }
        
        # Для специальных гороскопов
        self.special_mapping = {
            'love': 'love',
            'career': 'career'
        }
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
        }
        
        self.session = None
    
    async def _get_session(self):
        """Создает или возвращает существующую сессию"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(headers=self.headers)
        return self.session
    
    async def get_horoscope(self, sign_ru: str, period: str = "today") -> Optional[Dict]:
        """
        Получает гороскоп с Rambler
        
        Args:
            sign_ru: Знак зодиака на русском
            period: Период (today, tomorrow, week, month, love, career)
        
        Returns:
            Словарь с гороскопом или None
        """
        if sign_ru not in self.zodiac_mapping:
            logger.error(f"Неизвестный знак: {sign_ru}")
            return None
        
        sign_en = self.zodiac_mapping[sign_ru]
        
        # Строим URL в зависимости от периода
        if period in ['love', 'career']:
            # Специальные гороскопы могут быть на отдельных страницах
            url = f"{self.base_url}/{sign_en}/{self.special_mapping.get(period, period)}/"
        else:
            url = f"{self.base_url}/{sign_en}/{self.period_mapping.get(period, 'today')}/"
        
        logger.info(f"🌐 Парсим Rambler: {url}")
        
        try:
            session = await self._get_session()
            
            async with session.get(url, timeout=15, ssl=False) as response:
                if response.status != 200:
                    logger.warning(f"HTTP {response.status} для {url}")
                    return None
                
                html = await response.text()
                return self._parse_html(html, sign_ru, period, url)
                
        except asyncio.TimeoutError:
            logger.error(f"Таймаут при запросе к {url}")
        except Exception as e:
            logger.error(f"Ошибка парсинга Rambler: {e}")
        
        return None
    
    def _parse_html(self, html: str, sign: str, period: str, url: str) -> Optional[Dict]:
        """Парсит HTML и извлекает гороскоп"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Убираем ненужные элементы
        for elem in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            elem.decompose()
        
        # Стратегия 1: Ищем основные элементы с текстом
        text = None
        
        # Попробуем разные селекторы, которые могут содержать гороскоп
        selectors = [
            'article',
            '.article__text',
            '.content__text',
            '.text',
            '.horoscope__text',
            '.prediction',
            'main p',
            '.entry-content',
            '[class*="content"]',
            '[class*="text"]',
            '[class*="article"]',
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                # Собираем все тексты
                texts = []
                for elem in elements:
                    elem_text = elem.get_text(strip=True)
                    if (len(elem_text) > 100 and 
                        not any(word in elem_text.lower() for word in ['реклама', 'ad', 'читать также', 'подробнее'])):
                        texts.append(elem_text)
                
                if texts:
                    # Выбираем самый длинный текст
                    text = max(texts, key=len)
                    logger.debug(f"Найден текст через селектор: {selector}")
                    break
        
        # Стратегия 2: Ищем по структуре
        if not text:
            # Ищем все абзацы и фильтруем
            paragraphs = soup.find_all('p')
            valid_paragraphs = []
            
            for p in paragraphs:
                p_text = p.get_text(strip=True)
                # Отбираем достаточно длинные абзацы без рекламы
                if (len(p_text) > 80 and
                    not any(word in p_text.lower() for word in ['реклама', 'advertisement', 'читать также', '©'])):
                    valid_paragraphs.append(p_text)
            
            if valid_paragraphs:
                text = ' '.join(valid_paragraphs[:3])  # Берем первые 3 абзаца
                logger.debug(f"Найден текст через абзацы: {len(valid_paragraphs)} шт")
        
        # Стратегия 3: Поиск по ключевым словам
        if not text:
            import re
            # Ищем текст вокруг ключевых слов гороскопа
            pattern = r'(?:гороскоп|прогноз|сегодня|завтра|неделя|месяц).{50,500}'
            matches = re.findall(pattern, html, re.IGNORECASE | re.DOTALL)
            
            if matches:
                # Берем самый длинный матч и очищаем
                text = max(matches, key=len)
                text = re.sub(r'<[^>]+>', ' ', text)  # Убираем HTML теги
                text = re.sub(r'\s+', ' ', text).strip()
                logger.debug(f"Найден текст через regex: {len(text)} символов")
        
        if text:
            # Очищаем и форматируем текст
            text = self._clean_text(text)
            
            # Извлекаем дополнительную информацию
            additional_info = self._extract_additional_info(soup, sign)
            
            return {
                'success': True,
                'prediction': text,
                'date': datetime.now().strftime("%d.%m.%Y"),
                'url': url,
                'sign': sign,
                'period': period,
                'additional_info': additional_info,
                'source': 'Rambler.ru'
            }
        
        logger.warning(f"Не удалось извлечь текст с {url}")
        return None
    
    def _clean_text(self, text: str) -> str:
        """Очищает текст от лишнего"""
        if not text:
            return ""
        
        # Убираем HTML entities
        replacements = {
            '&nbsp;': ' ',
            '&mdash;': '—',
            '&ndash;': '–',
            '&laquo;': '«',
            '&raquo;': '»',
            '&quot;': '"',
            '&amp;': '&'
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        # Убираем множественные пробелы и переносы
        text = re.sub(r'\s+', ' ', text)
        
        # Обрезаем слишком длинный текст
        if len(text) > 2000:
            text = text[:2000] + "..."
        
        return text.strip()
    
    def _extract_additional_info(self, soup: BeautifulSoup, sign: str) -> list:
        """Извлекает дополнительную информацию из страницы"""
        info = []
        
        try:
            # Пытаемся найти дату
            date_elements = soup.find_all(['time', 'span', 'div'], 
                                         class_=re.compile(r'date|time', re.I))
            
            for elem in date_elements:
                date_text = elem.get_text(strip=True)
                if re.match(r'\d{1,2}\s*[а-я]+\s*\d{4}', date_text, re.I):
                    info.append(f"Дата: {date_text}")
                    break
            
            # Пытаемся найти числа и цвета в тексте
            full_text = soup.get_text()
            
            # Счастливые числа
            number_patterns = [
                r'счастливое число[:\s]*(\d+)',
                r'число дня[:\s]*(\d+)',
                r'удачное число[:\s]*(\d+)',
                r'лаки-число[:\s]*(\d+)'
            ]
            
            for pattern in number_patterns:
                matches = re.findall(pattern, full_text, re.I)
                if matches:
                    info.append(f"Счастливое число: {matches[0]}")
                    break
            
            # Цвета
            color_patterns = [
                r'цвет дня[:\s]*([а-яё\s-]+)',
                r'цвет удачи[:\s]*([а-яё\s-]+)',
                r'благоприятный цвет[:\s]*([а-яё\s-]+)'
            ]
            
            for pattern in color_patterns:
                matches = re.findall(pattern, full_text, re.I)
                if matches:
                    info.append(f"Цвет дня: {matches[0].strip()}")
                    break
            
            # Совместимость
            compat_pattern = r'совместимость[:\s]*([а-яё\s-]+)'
            compat_matches = re.findall(compat_pattern, full_text, re.I)
            if compat_matches:
                info.append(f"Совместимость: {compat_matches[0].strip()}")
                
        except Exception as e:
            logger.debug(f"Не удалось извлечь доп. информацию: {e}")
        
        # Если ничего не нашли, добавляем стандартные
        if not info:
            info = [
                "Источник: Rambler.ru",
                f"Актуально на: {datetime.now().strftime('%d.%m.%Y')}"
            ]
        
        return info
    
    async def close(self):
        """Закрывает сессию"""
        if self.session and not self.session.closed:
            await self.session.close()