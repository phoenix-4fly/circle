#!/bin/bash

# Скрипт для развертывания Agency Platform в development

echo "🚀 Развертывание Circle Agency Platform (Development)..."

# Остановка существующих контейнеров
echo "🛑 Остановка существующих контейнеров..."
docker-compose down

# Сборка образов
echo "🔨 Сборка Docker образов..."
docker-compose build

# Запуск сервисов
echo "▶️ Запуск сервисов..."
docker-compose up -d

# Ожидание запуска PostgreSQL
echo "⏳ Ожидание запуска PostgreSQL..."
sleep 10

# Применение миграций
echo "🗄️ Применение миграций..."
docker-compose exec agency-backend python manage.py migrate

# Создание статических файлов
echo "📁 Сборка статических файлов..."
docker-compose exec agency-backend python manage.py collectstatic --noinput

# Проверка статуса
echo "✅ Проверка статуса сервисов..."
docker-compose ps

echo ""
echo "🎉 Развертывание завершено!"
echo ""
echo "🌐 URLs:"
echo "API:      http://localhost:8002"
echo "Admin:    http://localhost:3001"
echo "API Docs: http://localhost:8002/api/docs/"
echo ""
echo "📊 Мониторинг:"
echo "Логи:     docker-compose logs -f"
echo "Backend:  docker-compose logs -f agency-backend"
echo "Frontend: docker-compose logs -f agency-frontend"