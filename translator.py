"""
МОДУЛЬ ПЕРЕВОДА ТЕКСТОВ
Использует различные переводчики для конвертации текстов
"""
import logging
from typing import Optional, Dict, List
import re

logger = logging.getLogger(__name__)

class Translator:
    """Класс для перевода текстов гороскопов"""
    
    def __init__(self):
        self.translators = {}
        self._init_translators()
        
        # Словарь для быстрого перевода астрологических терминов
        self.astro_dictionary = {
            # Английские термины
            'horoscope': 'гороскоп',
            'zodiac': 'зодиак',
            'sign': 'знак',
            'prediction': 'прогноз',
            'forecast': 'прогноз',
            'today': 'сегодня',
            'tomorrow': 'завтра',
            'week': 'неделя',
            'month': 'месяц',
            'year': 'год',
            'love': 'любовь',
            'career': 'карьера',
            'relationship': 'отношения',
            'money': 'деньги',
            'health': 'здоровье',
            'lucky': 'счастливый',
            'unlucky': 'несчастливый',
            'favorable': 'благоприятный',
            'unfavorable': 'неблагоприятный',
            'opportunity': 'возможность',
            'challenge': 'испытание',
            'success': 'успех',
            'failure': 'неудача',
            'energy': 'энергия',
            'mood': 'настроение',
            'intuition': 'интуиция',
            'patience': 'терпение',
            'creativity': 'творчество',
            
            # Знаки зодиака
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
            'pisces': 'Рыбы',
            
            # Планеты
            'sun': 'Солнце',
            'moon': 'Луна',
            'mercury': 'Меркурий',
            'venus': 'Венера',
            'mars': 'Марс',
            'jupiter': 'Юпитер',
            'saturn': 'Сатурн',
            'uranus': 'Уран',
            'neptune': 'Нептун',
            'pluto': 'Плутон',
            
            # Элементы
            'fire': 'огонь',
            'earth': 'земля',
            'air': 'воздух',
            'water': 'вода',
            
            # Камни
            'amethyst': 'аметист',
            'ruby': 'рубин',
            'sapphire': 'сапфир',
            'emerald': 'изумруд',
            'diamond': 'алмаз',
            'topaz': 'топаз',
            'garnet': 'гранат',
            'quartz': 'кварц',
            
            # Цвета
            'red': 'красный',
            'blue': 'синий',
            'green': 'зеленый',
            'yellow': 'желтый',
            'purple': 'фиолетовый',
            'gold': 'золотой',
            'silver': 'серебряный',
            'white': 'белый',
            'black': 'черный',
        }
        
        # Фразы для адаптации
        self.phrase_patterns = {
            r'today is (?:a|an) (.*?) day for': 'сегодня для вас {0} день',
            r'you should (.*?) today': 'сегодня вам следует {0}',
            r'the stars (.*?) for you': 'звезды {0} для вас',
            r'your (.*?) will be (.*?) today': 'ваш {0} сегодня будет {1}',
            r'it\'s (?:a|an) (.*?) time to': 'это {0} время, чтобы',
            r'expect (.*?) in your': 'ожидайте {0} в вашей',
            r'be careful with (.*?) today': 'будьте осторожны с {0} сегодня',
        }
    
    def _init_translators(self):
        """Инициализирует доступные переводчики"""
        try:
            import translators as ts
            self.translators['google'] = ts.google
            self.translators['yandex'] = ts.yandex
            self.translators['bing'] = ts.bing
            logger.info("✅ Переводчик translators загружен")
        except ImportError:
            logger.warning("❌ Библиотека translators не установлена")
        
        try:
            # Можно добавить другие переводчики
            pass
        except ImportError:
            pass
    
    def translate(self, text: str, from_lang: str = 'en', to_lang: str = 'ru') -> Optional[str]:
        """
        Переводит текст с использованием лучшего доступного переводчика
        
        Args:
            text: Текст для перевода
            from_lang: Исходный язык
            to_lang: Целевой язык
            
        Returns:
            Переведенный текст или None
        """
        if not text or from_lang == to_lang:
            return text
        
        # Проверяем, нужен ли перевод
        if not self._needs_translation(text, from_lang):
            return text
        
        logger.debug(f"Перевод текста ({len(text)} символов): {text[:50]}...")
        
        # Пробуем разные переводчики
        translated = None
        
        # 1. Сначала используем быстрый словарный перевод для астрологических терминов
        translated = self._quick_translate(text)
        if translated != text:
            logger.debug("Использован быстрый словарный перевод")
            return translated
        
        # 2. Пробуем библиотеку translators
        if 'google' in self.translators:
            try:
                import translators as ts
                translated = ts.translate_text(
                    text,
                    translator='google',
                    from_language=from_lang,
                    to_language=to_lang,
                    timeout=5
                )
                if translated:
                    logger.debug("Использован Google Переводчик")
                    return self._post_process(translated, text)
            except Exception as e:
                logger.debug(f"Google Переводчик не доступен: {e}")
        
        # 3. Пробуем Yandex
        if 'yandex' in self.translators and not translated:
            try:
                import translators as ts
                translated = ts.translate_text(
                    text,
                    translator='yandex',
                    from_language=from_lang,
                    to_language=to_lang,
                    timeout=5
                )
                if translated:
                    logger.debug("Использован Yandex Переводчик")
                    return self._post_process(translated, text)
            except Exception as e:
                logger.debug(f"Yandex Переводчик не доступен: {e}")
        
        # 4. Fallback: простой заменой по словарю
        if not translated:
            translated = self._fallback_translate(text)
            logger.debug("Использован fallback перевод")
        
        return self._post_process(translated, text)
    
    def _needs_translation(self, text: str, from_lang: str) -> bool:
        """Проверяет, нужен ли перевод текста"""
        if from_lang != 'en':
            return True
        
        # Простая эвристика для определения английского текста
        english_indicators = [
            'the ', ' and ', ' for ', ' you ', ' your ', ' with ', ' that ',
            ' this ', ' have ', ' will ', ' should ', ' could ', ' would '
        ]
        
        text_lower = text.lower()
        
        # Если текст короткий, проверяем по словарю
        if len(text) < 50:
            for eng_term in self.astro_dictionary:
                if eng_term in text_lower and len(eng_term) > 3:
                    return True
        
        # Для длинных текстов проверяем по индикаторам
        return any(indicator in text_lower for indicator in english_indicators)
    
    def _quick_translate(self, text: str) -> str:
        """Быстрый перевод по словарю астрологических терминов"""
        if not text:
            return text
        
        translated = text
        
        # Заменяем термины из словаря (сначала длинные, потом короткие)
        sorted_terms = sorted(self.astro_dictionary.items(), 
                            key=lambda x: len(x[0]), 
                            reverse=True)
        
        for eng, rus in sorted_terms:
            # Используем регулярные выражения для замены с учетом границ слов
            pattern = r'\b' + re.escape(eng) + r'\b'
            translated = re.sub(pattern, rus, translated, flags=re.IGNORECASE)
        
        # Адаптируем фразы
        for pattern, replacement in self.phrase_patterns.items():
            matches = re.finditer(pattern, translated, re.IGNORECASE)
            for match in matches:
                groups = match.groups()
                if groups:
                    # Заменяем с учетом групп
                    new_text = replacement.format(*groups)
                    translated = translated.replace(match.group(0), new_text)
        
        return translated
    
    def _fallback_translate(self, text: str) -> str:
        """Простой fallback перевод"""
        if not text:
            return text
        
        # Базовый словарь для перевода
        base_dict = {
            # Артикли и предлоги
            'the': '',  # В русском часто не нужен
            'a': '',
            'an': '',
            'in': 'в',
            'on': 'на',
            'at': 'в',
            'to': 'к',
            'for': 'для',
            'with': 'с',
            'by': 'от',
            'from': 'от',
            
            # Местоимения
            'i': 'я',
            'you': 'вы',
            'he': 'он',
            'she': 'она',
            'it': 'это',
            'we': 'мы',
            'they': 'они',
            'my': 'мой',
            'your': 'ваш',
            'his': 'его',
            'her': 'её',
            'our': 'наш',
            'their': 'их',
            
            # Глаголы
            'is': '',
            'are': '',
            'was': 'был',
            'were': 'были',
            'be': 'быть',
            'have': 'иметь',
            'has': 'имеет',
            'do': 'делать',
            'does': 'делает',
            'will': 'будет',
            'would': 'бы',
            'should': 'должен',
            'could': 'мог',
            'can': 'может',
            'may': 'может',
            'might': 'может',
            
            # Наречия
            'very': 'очень',
            'too': 'слишком',
            'also': 'также',
            'only': 'только',
            'just': 'просто',
            'really': 'действительно',
            'actually': 'фактически',
            
            # Союзы
            'and': 'и',
            'but': 'но',
            'or': 'или',
            'because': 'потому что',
            'if': 'если',
            'when': 'когда',
            'where': 'где',
            'why': 'почему',
            'how': 'как',
            
            # Вопросы
            'what': 'что',
            'who': 'кто',
            'which': 'который',
        }
        
        # Объединяем словари
        combined_dict = {**base_dict, **self.astro_dictionary}
        
        translated = text
        
        # Заменяем слова (сначала длинные)
        sorted_items = sorted(combined_dict.items(), 
                            key=lambda x: len(x[0]), 
                            reverse=True)
        
        for eng, rus in sorted_items:
            if rus:  # Пропускаем пустые замены
                pattern = r'\b' + re.escape(eng) + r'\b'
                translated = re.sub(pattern, rus, translated, flags=re.IGNORECASE)
        
        return translated
    
    def _post_process(self, translated: str, original: str) -> str:
        """Постобработка переведенного текста"""
        if not translated:
            return original
        
        # 1. Убираем лишние пробелы
        translated = re.sub(r'\s+', ' ', translated).strip()
        
        # 2. Исправляем пунктуацию
        translated = re.sub(r'\s+([.,!?:;)])', r'\1', translated)  # Пробелы перед знаками
        translated = re.sub(r'([(])\s+', r'\1', translated)  # Пробелы после открывающих скобок
        
        # 3. Капитализация первого предложения
        if translated and translated[0].isalpha():
            translated = translated[0].upper() + translated[1:]
        
        # 4. Заменяем двойные кавычки на елочки если нужно
        translated = translated.replace('"', '«').replace('"', '»')
        
        # 5. Проверяем длину
        if len(translated) > 2000:
            translated = translated[:2000] + "..."
        
        return translated
    
    def translate_horoscope(self, horoscope_data: Dict) -> Dict:
        """
        Переводит весь гороскоп (текст и дополнительную информацию)
        
        Args:
            horoscope_data: Словарь с данными гороскопа
            
        Returns:
            Переведенные данные
        """
        if not horoscope_data:
            return horoscope_data
        
        result = horoscope_data.copy()
        
        # Переводим основной текст
        if 'prediction' in result and result['prediction']:
            result['prediction'] = self.translate(result['prediction'])
        
        # Переводим дополнительную информацию
        if 'additional_info' in result and result['additional_info']:
            translated_info = []
            for info in result['additional_info']:
                if isinstance(info, str):
                    translated_info.append(self.translate(info))
                else:
                    translated_info.append(info)
            result['additional_info'] = translated_info
        
        # Добавляем метку о переводе
        if 'prediction' in result and result['prediction'] != horoscope_data.get('prediction', ''):
            if 'additional_info' not in result:
                result['additional_info'] = []
            result['additional_info'].append("Переведено автоматически")
        
        return result
    
    def is_available(self) -> bool:
        """Проверяет, доступен ли переводчик"""
        return len(self.translators) > 0 or bool(self.astro_dictionary)

# Глобальный экземпляр переводчика
translator = Translator()