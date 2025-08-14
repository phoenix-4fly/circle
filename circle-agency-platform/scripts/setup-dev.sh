#!/bin/bash

# Скрипт для настройки среды разработки Circle Agency Platform

echo "🚀 Настройка среды разработки Circle Agency Platform..."

# Создание .env файлов если их нет
if [ ! -f ../agency-backend/.env ]; then
    echo "📄 Создание .env файла для backend..."
    cp ../.env.example ../agency-backend/.env
fi

if [ ! -f ../agency-frontend/.env.local ]; then
    echo "📄 .env.local для frontend уже создан"
fi

# Установка зависимостей Python
echo "🐍 Установка зависимостей Python..."
cd ../agency-backend
pip install -r requirements.txt

# Создание и применение миграций
echo "🗄️ Создание миграций..."
python manage.py makemigrations

echo "🗄️ Применение миграций..."
python manage.py migrate

# Создание суперпользователя (опционально)
echo "👤 Хотите создать суперпользователя? (y/n)"
read -r create_superuser
if [ "$create_superuser" = "y" ]; then
    python manage.py createsuperuser
fi

# Установка зависимостей Node.js
echo "📦 Установка зависимостей Node.js..."
cd ../agency-frontend
npm install

echo "✅ Среда разработки готова!"
echo ""
echo "🔧 Команды для запуска:"
echo "Backend:  cd agency-backend && python manage.py runserver 8002"
echo "Frontend: cd agency-frontend && npm run dev"
echo "Docker:   docker-compose up"
echo ""
echo "🌐 URLs:"
echo "API:      http://localhost:8002"
echo "Admin:    http://localhost:3001"
echo "API Docs: http://localhost:8002/api/docs/"