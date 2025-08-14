# Шаблоны программ туров по категориям

TOUR_CATEGORY_TEMPLATES = {
    "Культурный туризм": {
        "description": "Исторические места, музеи, архитектурные памятники",
        "main_params": [
            {"name": "hotel_included", "label": "🏨 Проживание в отеле включено", "type": "boolean", "default": True},
            {"name": "meals_included", "label": "🍽️ Питание включено", "type": "select", "options": [
                {"value": "none", "text": "Не включено"},
                {"value": "breakfast", "text": "Завтрак"},
                {"value": "half_board", "text": "Полупансион"},
                {"value": "full_board", "text": "Полный пансион"}
            ]},
            {"name": "guide_included", "label": "👨‍🏫 Гид включен", "type": "boolean", "default": True},
            {"name": "transport_included", "label": "🚌 Транспорт включен", "type": "boolean", "default": True},
            {"name": "entrance_fees", "label": "🎫 Входные билеты", "type": "select", "options": [
                {"value": "included", "text": "Включены в стоимость"},
                {"value": "extra", "text": "Оплачиваются отдельно"},
                {"value": "optional", "text": "По желанию"}
            ]},
            {"name": "group_size", "label": "👥 Размер группы", "type": "text", "placeholder": "Например: 2-15 человек"},
            {"name": "booking_notice", "label": "📅 Предварительное бронирование", "type": "text", "placeholder": "За сколько дней"}
        ],
        "typical_activities": [
            {"type": "sightseeing", "name": "🏛️ Осмотр достопримечательностей"},
            {"type": "museum", "name": "🏛️ Посещение музея", "extra_fields": ["entrance_fee", "guide_language"]},
            {"type": "historical", "name": "📿 Исторический объект", "extra_fields": ["entrance_fee", "guide_language"]},
            {"type": "cultural", "name": "🎭 Культурное мероприятие"},
            {"type": "architecture", "name": "🏗️ Архитектурный памятник", "extra_fields": ["entrance_fee", "guide_language"]},
            {"type": "guided_tour", "name": "👨‍🏫 Экскурсия с гидом"},
        ],
        "day_templates": {
            "arrival": "Прибытие, размещение в отеле, ознакомительная прогулка",
            "full_day": "Экскурсионная программа по историческим местам города",
            "departure": "Свободное время, трансфер в аэропорт"
        }
    },
    
    "Горный туризм": {
        "description": "Треккинг, альпинизм, горные маршруты",
        "main_params": [
            {"name": "max_altitude", "label": "⛰️ Максимальная высота", "type": "number", "placeholder": "Например: 3500", "suffix": "м над уровнем моря"},
            {"name": "difficulty_level", "label": "💪 Общая сложность тура", "type": "select", "options": [
                {"value": "easy", "text": "🟢 Легкий (новички)"},
                {"value": "moderate", "text": "🟡 Средний (опыт желателен)"},
                {"value": "hard", "text": "🔴 Сложный (опытные туристы)"},
                {"value": "extreme", "text": "⚫ Экстремальный (профессионалы)"}
            ]},
            {"name": "total_distance", "label": "📏 Общая дистанция", "type": "number", "placeholder": "Например: 45", "suffix": "км"},
            {"name": "daily_distance", "label": "🚶 Дневные переходы", "type": "text", "placeholder": "Например: 5-8 км в день"},
            {"name": "equipment_required", "label": "🎒 Необходимое снаряжение", "type": "textarea", "placeholder": "Треккинговая обувь, рюкзак, спальник..."},
            {"name": "fitness_requirement", "label": "🏃 Требования к физподготовке", "type": "select", "options": [
                {"value": "low", "text": "Низкие"},
                {"value": "medium", "text": "Средние"},
                {"value": "high", "text": "Высокие"},
                {"value": "extreme", "text": "Экстремальные"}
            ]},
            {"name": "weather_dependency", "label": "🌤️ Зависимость от погоды", "type": "boolean", "default": True},
            {"name": "accommodation_type", "label": "🏕️ Тип размещения", "type": "select", "options": [
                {"value": "hotel", "text": "Отель/гостевой дом"},
                {"value": "tent", "text": "Палатки"},
                {"value": "mixed", "text": "Смешанное"},
                {"value": "basic", "text": "Базовые условия"}
            ]}
        ],
        "typical_activities": [
            {"type": "trekking", "name": "🥾 Треккинг", "extra_fields": ["altitude", "difficulty_mountain", "equipment"]},
            {"type": "climbing", "name": "🧗 Восхождение", "extra_fields": ["altitude", "difficulty_mountain", "equipment"]},
            {"type": "hiking", "name": "🚶 Пешая прогулка", "extra_fields": ["altitude", "difficulty_mountain", "equipment"]},
            {"type": "viewpoint", "name": "🌄 Смотровая площадка"},
            {"type": "equipment_check", "name": "🎒 Проверка снаряжения"},
            {"type": "acclimatization", "name": "🏔️ Акклиматизация"},
            {"type": "weather_check", "name": "🌤️ Проверка погоды"},
        ],
        "day_templates": {
            "arrival": "Прибытие, размещение, проверка снаряжения",
            "acclimatization": "День акклиматизации, легкие прогулки",
            "trekking": "Треккинг по горным тропам",
            "summit": "Восхождение на вершину",
            "descent": "Спуск, возвращение в базовый лагерь",
            "departure": "Возвращение в город"
        }
    },
    
    "Приключенческий туризм": {
        "description": "Экстремальные активности, приключения", 
        "main_params": [
            {"name": "risk_level", "label": "⚠️ Уровень риска", "type": "select", "options": [
                {"value": "low", "text": "🟢 Низкий"},
                {"value": "moderate", "text": "🟡 Умеренный"},
                {"value": "high", "text": "🔴 Высокий"},
                {"value": "extreme", "text": "⚫ Экстремальный"}
            ]},
            {"name": "min_age", "label": "👶 Минимальный возраст", "type": "number", "placeholder": "Например: 16", "suffix": "лет"},
            {"name": "max_age", "label": "👴 Максимальный возраст", "type": "number", "placeholder": "Например: 55", "suffix": "лет"},
            {"name": "medical_requirements", "label": "🏥 Медицинские требования", "type": "textarea", "placeholder": "Справка о состоянии здоровья, ограничения..."},
            {"name": "insurance_required", "label": "🛡️ Страховка обязательна", "type": "boolean", "default": True},
            {"name": "equipment_provided", "label": "🎯 Снаряжение предоставляется", "type": "boolean", "default": False},
            {"name": "instructor_included", "label": "👨‍🏫 Инструктор включен", "type": "boolean", "default": True},
            {"name": "group_limit", "label": "👥 Максимум участников", "type": "number", "placeholder": "Например: 8", "suffix": "человек"}
        ],
        "typical_activities": [
            {"type": "extreme", "name": "⚡ Экстремальная активность", "extra_fields": ["safety_level", "age_limit", "safety_requirements"]},
            {"type": "adventure", "name": "🚀 Приключение", "extra_fields": ["safety_level", "age_limit", "safety_requirements"]},
            {"type": "safety_briefing", "name": "🦺 Инструктаж по безопасности"},
            {"type": "equipment_training", "name": "🛡️ Обучение снаряжению"},
            {"type": "adrenaline", "name": "💥 Адреналиновое развлечение", "extra_fields": ["safety_level", "age_limit", "safety_requirements"]},
            {"type": "challenge", "name": "🎯 Испытание"},
        ],
        "day_templates": {
            "arrival": "Прибытие, инструктаж по безопасности",
            "training": "Обучение технике безопасности и работе со снаряжением",
            "adventure": "Основная приключенческая программа",
            "extreme": "Экстремальные активности",
            "departure": "Завершение программы, отъезд"
        }
    },
    
    "Активный отдых": {
        "description": "Спорт, активности, фитнес на природе",
        "main_params": [
            {"name": "activity_intensity", "label": "⚡ Интенсивность активностей", "type": "select", "options": [
                {"value": "light", "text": "🟢 Легкая"},
                {"value": "moderate", "text": "🟡 Умеренная"},
                {"value": "high", "text": "🔴 Высокая"},
                {"value": "very_high", "text": "⚫ Очень высокая"}
            ]},
            {"name": "sports_equipment", "label": "🏃 Спортивное оборудование", "type": "select", "options": [
                {"value": "included", "text": "Включено в стоимость"},
                {"value": "rental", "text": "Аренда отдельно"},
                {"value": "own", "text": "Свое оборудование"}
            ]},
            {"name": "coaching_included", "label": "👨‍🏫 Тренер/инструктор", "type": "boolean", "default": True},
            {"name": "skill_level", "label": "📈 Требуемый уровень навыков", "type": "select", "options": [
                {"value": "beginner", "text": "Новичок"},
                {"value": "intermediate", "text": "Средний"},
                {"value": "advanced", "text": "Продвинутый"},
                {"value": "expert", "text": "Эксперт"}
            ]},
            {"name": "water_activities", "label": "🌊 Водные активности", "type": "boolean", "default": False},
            {"name": "safety_equipment", "label": "🦺 Защитное снаряжение", "type": "boolean", "default": True},
            {"name": "weather_indoor", "label": "🏠 Есть крытые помещения", "type": "boolean", "default": False}
        ],
        "typical_activities": [
            {"type": "sports", "name": "⚽ Спортивная активность", "extra_fields": ["fitness_level", "equipment_provided"]},
            {"type": "fitness", "name": "💪 Фитнес/тренировка", "extra_fields": ["fitness_level", "equipment_provided"]},
            {"type": "swimming", "name": "🏊 Плавание"},
            {"type": "cycling", "name": "🚴 Велоспорт"},
            {"type": "water_sports", "name": "🏄 Водный спорт", "extra_fields": ["fitness_level", "equipment_provided"]},
            {"type": "team_building", "name": "🤝 Командообразование"},
        ],
        "day_templates": {
            "arrival": "Прибытие, размещение, ознакомление с программой",
            "active": "Активная программа: спорт и развлечения",
            "water": "Водные виды спорта и развлечения",
            "team": "Командные игры и активности",
            "departure": "Свободное время, отъезд"
        }
    }
}

# Базовые активности для всех категорий
BASE_ACTIVITIES = [
    {"type": "transport", "name": "🚌 Переезд/транспорт"},
    {"type": "meal", "name": "🍽️ Прием пищи"},
    {"type": "hotel", "name": "🏨 Размещение в отеле"},
    {"type": "rest", "name": "😴 Отдых/свободное время"},
    {"type": "other", "name": "🔧 Другое"}
]

# Поля для дополнительной информации по типам активностей
ACTIVITY_EXTRA_FIELDS = {
    "entrance_fee": {
        "type": "text",
        "label": "💰 Стоимость входного билета",
        "placeholder": "Например: 50 000 сум"
    },
    "guide_language": {
        "type": "select",
        "label": "🗣️ Язык экскурсии",
        "options": [
            {"value": "uz", "text": "🇺🇿 Узбекский"},
            {"value": "ru", "text": "🇷🇺 Русский"},
            {"value": "en", "text": "🇬🇧 Английский"},
            {"value": "mixed", "text": "🌍 Смешанный"}
        ]
    },
    "altitude": {
        "type": "number",
        "label": "📏 Высота над уровнем моря (м)",
        "placeholder": "Например: 2500"
    },
    "difficulty_mountain": {
        "type": "select",
        "label": "💪 Уровень сложности",
        "options": [
            {"value": "easy", "text": "🟢 Легко (новички)"},
            {"value": "moderate", "text": "🟡 Средне (опыт желателен)"},
            {"value": "hard", "text": "🔴 Сложно (опытные туристы)"},
            {"value": "extreme", "text": "⚫ Экстремально (профессионалы)"}
        ]
    },
    "equipment": {
        "type": "text",
        "label": "🎒 Необходимое снаряжение",
        "placeholder": "Например: треккинговые ботинки, рюкзак"
    },
    "safety_level": {
        "type": "select",
        "label": "🛡️ Уровень безопасности",
        "options": [
            {"value": "safe", "text": "🟢 Безопасно"},
            {"value": "moderate_risk", "text": "🟡 Умеренный риск"},
            {"value": "high_risk", "text": "🔴 Высокий риск"}
        ]
    },
    "age_limit": {
        "type": "text",
        "label": "👶 Возрастные ограничения",
        "placeholder": "Например: от 16 лет"
    },
    "safety_requirements": {
        "type": "textarea",
        "label": "📋 Требования безопасности",
        "placeholder": "Медицинская справка, опыт и т.д."
    },
    "fitness_level": {
        "type": "select",
        "label": "💪 Требуемый уровень подготовки",
        "options": [
            {"value": "beginner", "text": "🟢 Начальный"},
            {"value": "intermediate", "text": "🟡 Средний"},
            {"value": "advanced", "text": "🔴 Продвинутый"}
        ]
    },
    "equipment_provided": {
        "type": "text",
        "label": "🏃 Предоставляемое оборудование",
        "placeholder": "Например: велосипеды, защитная экипировка"
    }
}

def get_category_template(category_name):
    """Получить шаблон для категории"""
    return TOUR_CATEGORY_TEMPLATES.get(category_name, {})

def get_activities_for_category(category_name):
    """Получить список активностей для категории"""
    template = get_category_template(category_name)
    activities = template.get("typical_activities", [])
    return activities + BASE_ACTIVITIES

def get_extra_fields_for_activity(activity_type):
    """Получить дополнительные поля для типа активности"""
    # Находим активность в шаблонах
    for category_template in TOUR_CATEGORY_TEMPLATES.values():
        for activity in category_template.get("typical_activities", []):
            if activity["type"] == activity_type:
                extra_fields = activity.get("extra_fields", [])
                return [ACTIVITY_EXTRA_FIELDS.get(field_name) for field_name in extra_fields if field_name in ACTIVITY_EXTRA_FIELDS]
    return []
