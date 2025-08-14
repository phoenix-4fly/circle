import os
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import TravelAgency


@receiver(post_save, sender=TravelAgency)
def create_agency_media_folders(sender, instance, created, **kwargs):
    """
    Автоматически создает папки для медиафайлов при создании нового агентства
    """
    if created:  # Только при создании нового агентства
        # Создаем безопасное имя папки из названия агентства
        agency_name = "".join(c for c in instance.name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        agency_name = agency_name.replace(' ', '_').lower()
        
        # Создаем структуру папок
        media_root = settings.MEDIA_ROOT
        agency_folder = os.path.join(media_root, 'agency_media', agency_name)
        
        # Создаем папки на несколько лет вперед
        from datetime import datetime
        current_year = datetime.now().year
        
        for year in range(current_year, current_year + 3):  # На 3 года вперед
            for month in range(1, 13):  # 12 месяцев
                folder_path = os.path.join(agency_folder, str(year), f"{month:02d}")
                os.makedirs(folder_path, exist_ok=True)
        
        # Создаем файл README для агентства
        readme_path = os.path.join(agency_folder, 'README.txt')
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(f"""
📁 Папка медиафайлов для агентства: {instance.name}
════════════════════════════════════════════════════════

🏢 Агентство: {instance.name}
📧 Email: {instance.email}
📞 Телефон: {instance.phone_number}
🌐 Сайт: {instance.website}

📂 Структура папок:
   └── agency_media/{agency_name}/
       ├── 2025/
       │   ├── 01/ (январь)
       │   ├── 02/ (февраль)
       │   └── ... (остальные месяцы)
       ├── 2026/
       └── 2027/

ℹ️ Все медиафайлы (изображения и видео), загружаемые через админ панель,
   автоматически сохраняются в папках по годам и месяцам.

⚠️ ВАЖНО: 
   - Каждое агентство видит только свои медиафайлы
   - Файлы автоматически организуются по дате загрузки
   - Поддерживаются форматы: JPG, PNG, GIF, MP4, AVI, MOV, WEBM

🎯 Для загрузки медиафайлов используйте раздел "Медиафайлы" в админ панели.

───────────────────────────────────────────────────────
Создано: {datetime.now().strftime('%d.%m.%Y %H:%M')}
Система: Circle Agency Platform
            """.strip())
        
        print(f"✅ Созданы папки медиафайлов для агентства: {instance.name}")
        print(f"📁 Путь: {agency_folder}")


@receiver(post_save, sender=TravelAgency)
def log_agency_creation(sender, instance, created, **kwargs):
    """
    Логирует создание нового агентства
    """
    if created:
        print(f"🏢 Новое агентство создано: {instance.name}")
        print(f"📧 Email: {instance.email}")
        print(f"📞 Телефон: {instance.phone_number}")
        print(f"🔑 ID: {instance.id}")
