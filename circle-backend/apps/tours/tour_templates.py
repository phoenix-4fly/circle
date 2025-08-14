"""
Умные шаблоны программ туров на основе категорий
"""
from typing import Dict, List, Any


class TourProgramTemplate:
    """Базовый класс для шаблонов программ туров"""
    
    def __init__(self, tour):
        self.tour = tour
        self.category_name = tour.type.name.lower() if tour.type else ""
    
    def get_program_overview(self) -> str:
        """Возвращает обзор программы тура"""
        return f"Программа {self.tour.duration_days}-дневного тура"
    
    def get_important_notes(self) -> str:
        """Возвращает важные заметки"""
        return "Уточняйте детали у менеджера"
    
    def get_day_templates(self) -> List[Dict[str, Any]]:
        """Возвращает шаблоны дней"""
        days = []
        for day_num in range(1, self.tour.duration_days + 1):
            days.append({
                'day_number': day_num,
                'title': f"День {day_num}",
                'description': f"Программа {day_num}-го дня тура",
                'difficulty_level': 'easy',
                'meals_included': 'none'
            })
        return days
    
    def get_activity_templates(self, day_number: int) -> List[Dict[str, Any]]:
        """Возвращает шаблоны активностей для дня"""
        return []


class CulturalTourTemplate(TourProgramTemplate):
    """Шаблон для культурного туризма"""
    
    def get_program_overview(self) -> str:
        return f"""Культурно-познавательный {self.tour.duration_days}-дневный тур "{self.tour.title}". 
        
Вы познакомитесь с богатой историей и культурой региона, посетите знаменитые архитектурные памятники, музеи и исторические места. Программа включает экскурсии с профессиональным гидом, посещение объектов всемирного наследия ЮНЕСКО, знакомство с местными традициями и ремеслами."""
    
    def get_important_notes(self) -> str:
        return """🏛️ ВАЖНЫЕ ЗАМЕТКИ ДЛЯ КУЛЬТУРНОГО ТУРА:

• Удобная обувь обязательна для длительных экскурсий
• Головной убор и солнцезащитный крем в летний период
• Входные билеты в музеи и памятники включены в стоимость
• Фотосъемка в некоторых местах может быть ограничена
• Рекомендуется захватить воду и легкие перекусы
• Соблюдайте дресс-код при посещении религиозных объектов
• Время работы музеев может изменяться по дням недели

📅 ВКЛЮЧЕНО В СТОИМОСТЬ:
• Входные билеты во все объекты программы
• Услуги профессионального гида
• Транспортное обслуживание по программе
• Проживание в отелях (если предусмотрено)

💰 НЕ ВКЛЮЧЕНО:
• Питание (кроме указанного в программе)
• Личные расходы и сувениры
• Дополнительные экскурсии вне программы
• Страхование"""
    
    def get_day_templates(self) -> List[Dict[str, Any]]:
        days = []
        for day_num in range(1, self.tour.duration_days + 1):
            if day_num == 1:
                days.append({
                    'day_number': day_num,
                    'title': f"Прибытие. Знакомство с городом",
                    'description': "Встреча группы, размещение, обзорная экскурсия по городу с посещением основных достопримечательностей",
                    'difficulty_level': 'easy',
                    'meals_included': 'dinner',
                    'start_time': '09:00',
                    'end_time': '18:00',
                    'accommodation_info': 'Размещение в отеле 3-4* в центре города'
                })
            elif day_num == self.tour.duration_days:
                days.append({
                    'day_number': day_num,
                    'title': f"Завершение программы. Отъезд",
                    'description': "Завершающие экскурсии, свободное время для покупок, трансфер к месту отъезда",
                    'difficulty_level': 'easy',
                    'meals_included': 'breakfast',
                    'start_time': '09:00',
                    'end_time': '15:00'
                })
            else:
                days.append({
                    'day_number': day_num,
                    'title': f"Культурная программа - день {day_num}",
                    'description': "Насыщенная экскурсионная программа с посещением исторических памятников, музеев и культурных объектов",
                    'difficulty_level': 'easy',
                    'meals_included': 'breakfast_lunch',
                    'start_time': '09:00',
                    'end_time': '17:00'
                })
        return days
    
    def get_activity_templates(self, day_number: int) -> List[Dict[str, Any]]:
        if day_number == 1:
            return [
                {'order': 1, 'time': '09:00', 'title': 'Встреча группы', 'activity_type': 'accommodation', 'duration_minutes': 60},
                {'order': 2, 'time': '10:00', 'title': 'Размещение в отеле', 'activity_type': 'accommodation', 'duration_minutes': 60},
                {'order': 3, 'time': '11:00', 'title': 'Обзорная экскурсия по городу', 'activity_type': 'sightseeing', 'duration_minutes': 180},
                {'order': 4, 'time': '14:00', 'title': 'Обед', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 5, 'time': '15:00', 'title': 'Посещение главного музея', 'activity_type': 'museum', 'duration_minutes': 120},
                {'order': 6, 'time': '17:00', 'title': 'Прогулка по историческому центру', 'activity_type': 'sightseeing', 'duration_minutes': 90}
            ]
        else:
            return [
                {'order': 1, 'time': '09:00', 'title': 'Завтрак', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 2, 'time': '10:00', 'title': 'Экскурсия по архитектурным памятникам', 'activity_type': 'sightseeing', 'duration_minutes': 180},
                {'order': 3, 'time': '13:00', 'title': 'Обед в национальном ресторане', 'activity_type': 'meal', 'duration_minutes': 90},
                {'order': 4, 'time': '14:30', 'title': 'Посещение ремесленных мастерских', 'activity_type': 'sightseeing', 'duration_minutes': 120},
                {'order': 5, 'time': '16:30', 'title': 'Свободное время', 'activity_type': 'rest', 'duration_minutes': 90}
            ]


class MountainTourTemplate(TourProgramTemplate):
    """Шаблон для горного туризма/треккинга"""
    
    def get_program_overview(self) -> str:
        return f"""Горный {self.tour.duration_days}-дневный тур "{self.tour.title}".

Приключенческий тур для любителей активного отдыха и горных пейзажей. Программа включает треккинг по живописным маршрутам, восхождения на смотровые точки, знакомство с горной природой и культурой местных жителей. Подходит для людей с базовой физической подготовкой."""
    
    def get_important_notes(self) -> str:
        return """🏔️ ВАЖНЫЕ ЗАМЕТКИ ДЛЯ ГОРНОГО ТУРА:

⚠️ ТРЕБОВАНИЯ К УЧАСТНИКАМ:
• Базовая физическая подготовка обязательна
• Опыт пеших походов желателен
• Возраст участников: от 16 до 65 лет
• Медицинские противопоказания: проблемы с сердцем, давлением

🎒 НЕОБХОДИМОЕ СНАРЯЖЕНИЕ:
• Треккинговые ботинки (обязательно!)
• Рюкзак 30-40 литров
• Теплая одежда и дождевик
• Солнцезащитные очки и крем
• Головной убор и перчатки
• Личная аптечка

🌡️ ПОГОДНЫЕ УСЛОВИЯ:
• Температура в горах: днем +15-25°C, ночью +5-15°C
• Возможны резкие изменения погоды
• УФ-излучение в горах повышено

📅 ВКЛЮЧЕНО В СТОИМОСТЬ:
• Услуги горного гида-проводника
• Групповое снаряжение (палатки, кухня)
• Транспорт к началу маршрута
• Все питание в походе
• Разрешения на посещение заповедных зон

💰 НЕ ВКЛЮЧЕНО:
• Личное снаряжение
• Страхование от несчастных случаев
• Дополнительные услуги гида
• Алкогольные напитки"""
    
    def get_day_templates(self) -> List[Dict[str, Any]]:
        days = []
        for day_num in range(1, self.tour.duration_days + 1):
            if day_num == 1:
                days.append({
                    'day_number': day_num,
                    'title': f"Подъезд к начальной точке маршрута",
                    'description': "Выезд к горам, инструктаж по безопасности, проверка снаряжения, начало треккинга",
                    'difficulty_level': 'moderate',
                    'meals_included': 'lunch_dinner',
                    'start_time': '07:00',
                    'end_time': '19:00',
                    'distance_km': 8.0
                })
            elif day_num == self.tour.duration_days:
                days.append({
                    'day_number': day_num,
                    'title': f"Завершение маршрута. Возвращение",
                    'description': "Финальный переход, спуск к транспорту, возвращение в город",
                    'difficulty_level': 'moderate',
                    'meals_included': 'breakfast_lunch',
                    'start_time': '07:00',
                    'end_time': '18:00',
                    'distance_km': 10.0
                })
            else:
                days.append({
                    'day_number': day_num,
                    'title': f"Горный переход - день {day_num}",
                    'description': "Треккинг по горным тропам, преодоление перевалов, отдых на смотровых площадках",
                    'difficulty_level': 'hard',
                    'meals_included': 'all_meals',
                    'start_time': '07:00',
                    'end_time': '17:00',
                    'distance_km': 12.0
                })
        return days
    
    def get_activity_templates(self, day_number: int) -> List[Dict[str, Any]]:
        if day_number == 1:
            return [
                {'order': 1, 'time': '07:00', 'title': 'Выезд из города', 'activity_type': 'transport', 'duration_minutes': 180},
                {'order': 2, 'time': '10:00', 'title': 'Инструктаж по безопасности', 'activity_type': 'other', 'duration_minutes': 30},
                {'order': 3, 'time': '10:30', 'title': 'Проверка снаряжения', 'activity_type': 'other', 'duration_minutes': 30},
                {'order': 4, 'time': '11:00', 'title': 'Начало треккинга', 'activity_type': 'activity', 'duration_minutes': 240},
                {'order': 5, 'time': '15:00', 'title': 'Обед на природе', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 6, 'time': '16:00', 'title': 'Переход к лагерю', 'activity_type': 'activity', 'duration_minutes': 180},
                {'order': 7, 'time': '19:00', 'title': 'Установка лагеря, ужин', 'activity_type': 'accommodation', 'duration_minutes': 120}
            ]
        else:
            return [
                {'order': 1, 'time': '07:00', 'title': 'Подъем, завтрак', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 2, 'time': '08:00', 'title': 'Сборка лагеря', 'activity_type': 'other', 'duration_minutes': 60},
                {'order': 3, 'time': '09:00', 'title': 'Горный переход', 'activity_type': 'activity', 'duration_minutes': 240},
                {'order': 4, 'time': '13:00', 'title': 'Обед на перевале', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 5, 'time': '14:00', 'title': 'Продолжение маршрута', 'activity_type': 'activity', 'duration_minutes': 180},
                {'order': 6, 'time': '17:00', 'title': 'Разбивка лагеря', 'activity_type': 'accommodation', 'duration_minutes': 120}
            ]


class AdventureTourTemplate(TourProgramTemplate):
    """Шаблон для приключенческого туризма"""
    
    def get_program_overview(self) -> str:
        return f"""Приключенческий {self.tour.duration_days}-дневный тур "{self.tour.title}".

Активный тур для любителей приключений и экстремального отдыха. Программа включает разнообразные виды активности: рафтинг, скалолазание, джип-туры, квадроциклы и другие приключенческие активности в сочетании с изучением природы региона."""
    
    def get_important_notes(self) -> str:
        return """🏄‍♂️ ВАЖНЫЕ ЗАМЕТКИ ДЛЯ ПРИКЛЮЧЕНЧЕСКОГО ТУРА:

⚠️ ТРЕБОВАНИЯ К УЧАСТНИКАМ:
• Хорошая физическая подготовка
• Отсутствие страха высоты (для некоторых активностей)
• Умение плавать (для водных активностей)
• Возраст: от 18 до 60 лет

🛡️ БЕЗОПАСНОСТЬ:
• Все активности проводятся с сертифицированными инструкторами
• Предоставляется профессиональное снаряжение
• Обязательный инструктаж перед каждой активностью
• Страхование от несчастных случаев рекомендуется

🎯 ВИДЫ АКТИВНОСТЕЙ:
• Рафтинг по горным рекам
• Скалолазание и виа феррата
• Джип-туры по пересеченной местности
• Квадроциклы и багги
• Зиплайн и веревочные парки
• Каньонинг и спелеология

📅 ВКЛЮЧЕНО В СТОИМОСТЬ:
• Все заявленные активности
• Профессиональные инструкторы
• Снаряжение и экипировка
• Транспорт по программе
• Питание по программе

💰 НЕ ВКЛЮЧЕНО:
• Личная экипировка
• Дополнительные активности
• Страхование
• Алкогольные напитки"""
    
    def get_day_templates(self) -> List[Dict[str, Any]]:
        days = []
        activities = ['рафтинг', 'скалолазание', 'джип-тур', 'квадроциклы', 'каньонинг']
        
        for day_num in range(1, self.tour.duration_days + 1):
            activity = activities[(day_num - 1) % len(activities)]
            
            if day_num == 1:
                days.append({
                    'day_number': day_num,
                    'title': f"Прибытие. Начало приключений - {activity}",
                    'description': f"Встреча группы, инструктаж по безопасности, первая активность - {activity}",
                    'difficulty_level': 'moderate',
                    'meals_included': 'lunch_dinner',
                    'start_time': '09:00',
                    'end_time': '18:00'
                })
            elif day_num == self.tour.duration_days:
                days.append({
                    'day_number': day_num,
                    'title': f"Финальное приключение. Отъезд",
                    'description': "Завершающая активность, подведение итогов, отъезд",
                    'difficulty_level': 'moderate',
                    'meals_included': 'breakfast_lunch',
                    'start_time': '09:00',
                    'end_time': '16:00'
                })
            else:
                days.append({
                    'day_number': day_num,
                    'title': f"Активный день - {activity}",
                    'description': f"Полный день активности: {activity} с дополнительными приключенческими элементами",
                    'difficulty_level': 'hard',
                    'meals_included': 'all_meals',
                    'start_time': '08:00',
                    'end_time': '18:00'
                })
        return days
    
    def get_activity_templates(self, day_number: int) -> List[Dict[str, Any]]:
        activities = ['рафтинг', 'скалолазание', 'джип-тур', 'квадроциклы', 'каньонинг']
        activity = activities[(day_number - 1) % len(activities)]
        
        if day_number == 1:
            return [
                {'order': 1, 'time': '09:00', 'title': 'Встреча группы, инструктаж', 'activity_type': 'other', 'duration_minutes': 60},
                {'order': 2, 'time': '10:00', 'title': f'Подготовка к {activity}', 'activity_type': 'other', 'duration_minutes': 30},
                {'order': 3, 'time': '10:30', 'title': f'Начало активности: {activity}', 'activity_type': 'activity', 'duration_minutes': 180},
                {'order': 4, 'time': '13:30', 'title': 'Обед', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 5, 'time': '14:30', 'title': f'Продолжение {activity}', 'activity_type': 'activity', 'duration_minutes': 180},
                {'order': 6, 'time': '17:30', 'title': 'Размещение, ужин', 'activity_type': 'accommodation', 'duration_minutes': 90}
            ]
        elif day_number == self.tour.duration_days:
            return [
                {'order': 1, 'time': '09:00', 'title': 'Завтрак', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 2, 'time': '10:00', 'title': 'Финальная активность', 'activity_type': 'activity', 'duration_minutes': 180},
                {'order': 3, 'time': '13:00', 'title': 'Обед', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 4, 'time': '14:00', 'title': 'Подведение итогов', 'activity_type': 'other', 'duration_minutes': 60},
                {'order': 5, 'time': '15:00', 'title': 'Отъезд', 'activity_type': 'transport', 'duration_minutes': 60}
            ]
        else:
            return [
                {'order': 1, 'time': '08:00', 'title': 'Завтрак', 'activity_type': 'meal', 'duration_minutes': 60},
                {'order': 2, 'time': '09:00', 'title': f'Подготовка к {activity}', 'activity_type': 'other', 'duration_minutes': 30},
                {'order': 3, 'time': '09:30', 'title': f'Основная активность: {activity}', 'activity_type': 'activity', 'duration_minutes': 240},
                {'order': 4, 'time': '13:30', 'title': 'Обед', 'activity_type': 'meal', 'duration_minutes': 90},
                {'order': 5, 'time': '15:00', 'title': f'Дополнительные элементы {activity}', 'activity_type': 'activity', 'duration_minutes': 180},
                {'order': 6, 'time': '18:00', 'title': 'Ужин, отдых', 'activity_type': 'rest', 'duration_minutes': 120}
            ]


def get_template_for_category(tour) -> TourProgramTemplate:
    """Возвращает подходящий шаблон для категории тура"""
    category_name = tour.type.name.lower() if tour.type else ""
    
    if 'культур' in category_name or 'историч' in category_name:
        return CulturalTourTemplate(tour)
    elif 'горн' in category_name or 'треккинг' in category_name or 'поход' in category_name:
        return MountainTourTemplate(tour)
    elif 'приключ' in category_name or 'активн' in category_name or 'экстрем' in category_name:
        return AdventureTourTemplate(tour)
    else:
        return TourProgramTemplate(tour)


def create_program_from_template(tour):
    """Создает программу тура на основе шаблона категории"""
    from .models import TourProgram, TourProgramDay, TourProgramActivity
    
    # Получаем шаблон для категории
    template = get_template_for_category(tour)
    
    # Создаем программу
    program = TourProgram.objects.create(
        tour=tour,
        overview=template.get_program_overview(),
        important_notes=template.get_important_notes()
    )
    
    # Создаем дни программы
    day_templates = template.get_day_templates()
    for day_data in day_templates:
        day = TourProgramDay.objects.create(
            program=program,
            **day_data
        )
        
        # Создаем активности для дня
        activity_templates = template.get_activity_templates(day_data['day_number'])
        for activity_data in activity_templates:
            TourProgramActivity.objects.create(
                day=day,
                **activity_data
            )
    
    return program
