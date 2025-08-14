#!/usr/bin/env python3
"""
Скрипт для создания тестовых медиафайлов
"""
import os
import django
from django.core.files.base import ContentFile
from PIL import Image
import io

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agency_platform.settings')
django.setup()

from media.models import Media
from agencies.models import TravelAgency
from users.models import AgencyUserProfile, User


def create_test_image(filename, size=(800, 600), color='blue'):
    """Создает тестовое изображение"""
    img = Image.new('RGB', size, color=color)
    
    # Добавляем текст на изображение
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(img)
    
    try:
        # Пытаемся использовать системный шрифт
        font = ImageFont.truetype('/System/Library/Fonts/Arial.ttf', 40)
    except:
        # Если не получается, используем базовый
        font = ImageFont.load_default()
    
    text = f"Test Image\n{filename}"
    draw.text((50, 50), text, fill='white', font=font)
    
    # Сохраняем в BytesIO
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    buffer.seek(0)
    
    return ContentFile(buffer.read(), filename)


def main():
    print("🎬 Создание тестовых медиафайлов...")
    
    # Получаем первое агентство или создаем тестовое
    try:
        agency = TravelAgency.objects.first()
        if not agency:
            print("Создаем тестовое агентство...")
            agency = TravelAgency.objects.create(
                name="Тестовое агентство",
                email="test@agency.com",
                phone_number="+998901234567"
            )
            print(f"✅ Создано агентство: {agency.name}")
    except Exception as e:
        print(f"❌ Ошибка создания агентства: {e}")
        return
    
    # Получаем первого пользователя или создаем
    try:
        user = User.objects.filter(is_staff=True).first()
        if not user:
            user = User.objects.create_user(
                username='testuser',
                email='test@test.com',
                password='test123',
                is_staff=True
            )
            print(f"✅ Создан пользователь: {user.username}")
    except Exception as e:
        print(f"❌ Ошибка создания пользователя: {e}")
        return
    
    # Создаем тестовые изображения
    test_images = [
        ("test-tour-1.jpg", (800, 600), 'lightblue'),
        ("test-tour-2.jpg", (800, 600), 'lightgreen'),
        ("test-tour-3.jpg", (800, 600), 'lightcoral'),
        ("test-gallery-1.jpg", (600, 400), 'gold'),
        ("test-gallery-2.jpg", (600, 400), 'orchid'),
    ]
    
    created_count = 0
    
    for filename, size, color in test_images:
        # Проверяем, существует ли уже такой файл
        if Media.objects.filter(title=filename.split('.')[0]).exists():
            print(f"⚠️ Файл {filename} уже существует, пропускаем...")
            continue
        
        try:
            # Создаем изображение
            image_file = create_test_image(filename, size, color)
            
            # Создаем запись в БД
            media = Media(
                title=filename.split('.')[0],
                description=f"Тестовое изображение {filename}",
                media_type='image',
                is_public=True,
                uploaded_by=user,
                agency=agency,
                tags='тест, изображение'
            )
            
            # Сохраняем файл
            media.file.save(filename, image_file, save=False)
            media.save()
            
            print(f"✅ Создано изображение: {filename} (ID: {media.id})")
            created_count += 1
            
        except Exception as e:
            print(f"❌ Ошибка создания {filename}: {e}")
    
    print(f"\n🎉 Создано {created_count} тестовых медиафайлов!")
    print(f"🏢 Агентство: {agency.name}")
    print(f"👤 Пользователь: {user.username}")
    print("\nТеперь можете тестировать модальные окна!")


if __name__ == '__main__':
    main()
