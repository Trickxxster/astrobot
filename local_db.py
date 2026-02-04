"""
ЛОКАЛЬНАЯ БАЗА ДАННЫХ ГОРОСКОПОВ
Содержит резервные прогнозы на случай отсутствия интернета
"""
import json
import os
import random
import logging
from datetime import datetime
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class LocalDatabase:
    """Локальная база данных с прогнозами"""
    
    def __init__(self, data_file: str = None):
        self.data_file = data_file or os.path.join(
            os.path.dirname(__file__), '..', 'data', 'horoscopes.json'
        )
        self.horoscopes = self._load_data()
        
        # Генерируем недостающие данные при инициализации
        if not self.horoscopes:
            self._generate_base_data()
        
        logger.info(f"✅ Локальная база загружена: {len(self.horoscopes)} знаков")
    
    def _load_data(self) -> Dict:
        """Загружает данные из JSON файла"""
        try:
            # Создаем директорию если нет
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Ошибка загрузки локальной базы: {e}")
        
        return {}
    
    def _save_data(self):
        """Сохраняет данные в JSON файл"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.horoscopes, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Ошибка сохранения локальной базы: {e}")
    
    def _generate_base_data(self):
        """Генерирует базовые данные для всех знаков"""
        logger.info("Генерация базовой локальной базы...")
        
        self.horoscopes = {}
        
        signs = ['Овен', 'Телец', 'Близнецы', 'Рак', 'Лев', 'Дева',
                'Весы', 'Скорпион', 'Стрелец', 'Козерог', 'Водолей', 'Рыбы']
        
        for sign in signs:
            self.horoscopes[sign] = {
                'today': self._generate_horoscope_text(sign, 'сегодня'),
                'tomorrow': self._generate_horoscope_text(sign, 'завтра'),
                'week': self._generate_horoscope_text(sign, 'неделю'),
                'month': self._generate_horoscope_text(sign, 'месяц'),
                'love': self._generate_horoscope_text(sign, 'любовный'),
                'career': self._generate_horoscope_text(sign, 'карьерный')
            }
        
        self._save_data()
        logger.info("Базовая локальная база сгенерирована")
    
    def _generate_horoscope_text(self, sign: str, period: str) -> Dict:
        """Генерирует текст гороскопа"""
        
        # Базовые фразы для разных периодов
        base_templates = {
            'сегодня': [
                "Сегодня {sign} ожидает день полный возможностей. {advice}",
                "На этот день для {sign} звезды предсказывают интересные события. {advice}",
                "Сегодняшний гороскоп для {sign} сулит положительные изменения. {advice}"
            ],
            'завтра': [
                "Завтра {sign} может рассчитывать на благоприятные обстоятельства. {advice}",
                "На завтрашний день для {sign} прогноз оптимистичный. {advice}",
                "Завтра {sign} ждут приятные сюрпризы. {advice}"
            ],
            'неделю': [
                "На неделю для {sign} ожидается период роста и развития. {advice}",
                "В течение недели {sign} сможет реализовать свои планы. {advice}",
                "На этой неделе звезды благоволят {sign}. {advice}"
            ],
            'месяц': [
                "На месяц для {sign} прогнозируется стабильность и прогресс. {advice}",
                "В этом месяце {sign} сможет достичь значительных результатов. {advice}",
                "Месячный гороскоп для {sign} предсказывает удачный период. {advice}"
            ],
            'любовный': [
                "В любви {sign} ждут романтические моменты. {advice}",
                "Личная жизнь {sign} будет насыщенной и интересной. {advice}",
                "Любовный гороскоп для {sign} сулит гармонию в отношениях. {advice}"
            ],
            'карьерный': [
                "В карьере {sign} ожидает профессиональный рост. {advice}",
                "Рабочие дела для {sign} сложатся удачно. {advice}",
                "Карьерный гороскоп для {sign} предсказывает успех в делах. {advice}"
            ]
        }
        
        # Советы для разных знаков
        advices = {
            'Овен': [
                "Будьте решительны и не бойтесь брать инициативу в свои руки.",
                "Ваша энергия привлечет нужных людей и возможности.",
                "Смелость будет вашим главным козырем в этот период."
            ],
            'Телец': [
                "Проявляйте терпение, и результаты не заставят себя ждать.",
                "Стабильность и упорство приведут вас к цели.",
                "Доверяйте своему чутью в финансовых вопросах."
            ],
            'Близнецы': [
                "Общение откроет новые перспективы и возможности.",
                "Не распыляйтесь, сосредоточьтесь на главном.",
                "Ваша любознательность приведет к интересным открытиям."
            ],
            'Рак': [
                "Прислушивайтесь к интуиции, она вас не подведет.",
                "Забота о близких принесет душевное удовлетворение.",
                "Создавайте уютную атмосферу вокруг себя."
            ],
            'Лев': [
                "Ваша харизма поможет добиться признания.",
                "Не бойтесь проявлять лидерские качества.",
                "Творческий подход будет оценен по достоинству."
            ],
            'Дева': [
                "Внимание к деталям принесет успех в делах.",
                "Планирование поможет избежать непредвиденных ситуаций.",
                "Ваша практичность будет как никогда кстати."
            ],
            'Весы': [
                "Гармония в отношениях принесет душевный покой.",
                "Справедливые решения укрепят вашу репутацию.",
                "Умение находить компромиссы будет ценным качеством."
            ],
            'Скорпион': [
                "Ваша проницательность поможет разобраться в сложных ситуациях.",
                "Не бойтесь глубинных преобразований.",
                "Страсть и решимость приведут к желаемому."
            ],
            'Стрелец': [
                "Оптимизм и любовь к приключениям откроют новые горизонты.",
                "Не бойтесь расширять границы своего мира.",
                "Философский подход поможет увидеть ситуацию в целом."
            ],
            'Козерог': [
                "Трудолюбие и дисциплина принесут заслуженные плоды.",
                "Долгосрочные планы начнут реализовываться.",
                "Ответственность будет оценена по достоинству."
            ],
            'Водолей': [
                "Инновационные идеи найдут поддержку и реализацию.",
                "Общение с единомышленниками принесет вдохновение.",
                "Не бойтесь быть оригинальным и идти своим путем."
            ],
            'Рыбы': [
                "Творческое вдохновение наполнит жизнь красками.",
                "Доверяйте своим чувствам и интуиции.",
                "Сострадание и понимание укрепят отношения с близкими."
            ]
        }
        
        # Дополнительная информация
        additional_info_templates = [
            ["Счастливое число: {number}", "Цвет дня: {color}", "Настроение: {mood}"],
            ["Удачный день: {day}", "Совместимость: {compat}", "Совет: {advice_short}"],
            ["Планета-покровитель: {planet}", "Элемент: {element}", "Камень: {stone}"]
        ]
        
        # Выбираем случайные данные
        template = random.choice(base_templates.get(period, base_templates['сегодня']))
        advice = random.choice(advices.get(sign, ["Верьте в себя и все получится."]))
        
        # Генерируем текст
        text = template.format(sign=sign, advice=advice)
        
        # Генерируем дополнительную информацию
        info_template = random.choice(additional_info_templates)
        
        additional_info = []
        for info in info_template:
            if "{number}" in info:
                additional_info.append(info.format(number=random.randint(1, 9)))
            elif "{color}" in info:
                colors = ['красный', 'синий', 'зеленый', 'желтый', 'фиолетовый', 'золотой']
                additional_info.append(info.format(color=random.choice(colors)))
            elif "{mood}" in info:
                moods = ['оптимистичное', 'спокойное', 'вдохновленное', 'энергичное']
                additional_info.append(info.format(mood=random.choice(moods)))
            elif "{day}" in info:
                days = ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота', 'воскресенье']
                additional_info.append(info.format(day=random.choice(days)))
            elif "{compat}" in info:
                compat_signs = list(advices.keys())
                additional_info.append(info.format(compat=random.choice(compat_signs)))
            elif "{advice_short}" in info:
                short_advices = ['действуйте', 'верьте', 'мечтайте', 'творите']
                additional_info.append(info.format(advice_short=random.choice(short_advices)))
            elif "{planet}" in info:
                planets = ['Марс', 'Венера', 'Меркурий', 'Луна', 'Солнце', 'Юпитер', 'Сатурн']
                additional_info.append(info.format(planet=random.choice(planets)))
            elif "{element}" in info:
                elements = ['Огонь', 'Земля', 'Воздух', 'Вода']
                additional_info.append(info.format(element=random.choice(elements)))
            elif "{stone}" in info:
                stones = ['аметист', 'рубин', 'сапфир', 'изумруд', 'топаз', 'гранат']
                additional_info.append(info.format(stone=random.choice(stones)))
        
        return {
            'text': text,
            'additional_info': additional_info
        }
    
    def get_horoscope(self, sign_ru: str, period: str = "today") -> Optional[Dict]:
        """
        Получает гороскоп из локальной базы
        
        Args:
            sign_ru: Знак зодиака на русском
            period: Период
            
        Returns:
            Словарь с гороскопом или None
        """
        period_map = {
            'today': 'сегодня',
            'tomorrow': 'завтра',
            'week': 'неделю',
            'month': 'месяц',
            'love': 'любовный',
            'career': 'карьерный'
        }
        
        period_ru = period_map.get(period, 'сегодня')
        
        if sign_ru not in self.horoscopes:
            logger.warning(f"Знак {sign_ru} не найден в локальной базе")
            return None
        
        if period_ru not in self.horoscopes[sign_ru]:
            logger.warning(f"Период {period_ru} не найден для {sign_ru}")
            return None
        
        data = self.horoscopes[sign_ru][period_ru]
        
        return {
            'success': True,
            'prediction': data['text'],
            'date': datetime.now().strftime("%d.%m.%Y"),
            'additional_info': data['additional_info'],
            'source': 'Локальная база данных',
            'is_local': True
        }
    
    def add_horoscope(self, sign_ru: str, period: str, text: str, additional_info: List[str] = None):
        """Добавляет новый гороскоп в базу"""
        period_map = {
            'today': 'сегодня',
            'tomorrow': 'завтра',
            'week': 'неделю',
            'month': 'месяц',
            'love': 'любовный',
            'career': 'карьерный'
        }
        
        period_ru = period_map.get(period, 'сегодня')
        
        if sign_ru not in self.horoscopes:
            self.horoscopes[sign_ru] = {}
        
        self.horoscopes[sign_ru][period_ru] = {
            'text': text,
            'additional_info': additional_info or []
        }
        
        self._save_data()
        logger.info(f"Добавлен гороскоп для {sign_ru} ({period_ru})")
    
    def get_all_signs(self) -> List[str]:
        """Возвращает список всех знаков в базе"""
        return list(self.horoscopes.keys())
    
    def get_stats(self) -> Dict:
        """Возвращает статистику базы"""
        total_horoscopes = 0
        for sign_data in self.horoscopes.values():
            total_horoscopes += len(sign_data)
        
        return {
            'total_signs': len(self.horoscopes),
            'total_horoscopes': total_horoscopes,
            'last_updated': datetime.fromtimestamp(
                os.path.getmtime(self.data_file)
            ).strftime("%d.%m.%Y %H:%M") if os.path.exists(self.data_file) else "Н/Д"
        }

# Создаем глобальный экземпляр
local_db = LocalDatabase()