# Circle Agency Management Platform - Архитектура

## 🏗️ Общая архитектура

```
Circle Ecosystem:
┌─────────────────────────────┐    ┌──────────────────────────────┐
│   Circle B2C Platform       │    │  Circle Agency Platform      │
│   (circles.uz)              │    │  (platform.circles.uz)      │
│                             │    │                              │
│  ┌─────────────────────┐    │    │  ┌─────────────────────┐     │
│  │   Frontend (Next)   │    │    │  │   Admin (Next.js)   │     │
│  │   Port: 3000        │    │    │  │   Port: 3001        │     │
│  └─────────────────────┘    │    │  └─────────────────────┘     │
│  ┌─────────────────────┐    │    │  ┌─────────────────────┐     │
│  │   Backend (Django)  │    │    │  │   API (Django)      │     │
│  │   Port: 8000        │    │    │  │   Port: 8002        │     │
│  └─────────────────────┘    │    │  └─────────────────────┘     │
└─────────────────────────────┘    └──────────────────────────────┘
             │                                       │
             └───────────────┐       ┌───────────────┘
                             │       │
                    ┌─────────────────────────┐
                    │   Shared Database       │
                    │   PostgreSQL            │
                    │   Port: 5432           │
                    └─────────────────────────┘
```

## 📊 Структура проекта

```
circle-agency-platform/
├── agency-backend/          # Django REST API
│   ├── agency_platform/     # Основные настройки
│   ├── agencies/           # Управление агентствами
│   ├── users/              # Пользователи агентств
│   ├── clients/            # CRM клиентов
│   ├── agency_tours/       # Управление турами
│   ├── bookings/           # Система бронирований
│   └── analytics/          # Аналитика и отчеты
├── agency-frontend/        # Next.js Admin Panel
│   ├── src/app/           # App Router страницы
│   ├── src/components/    # React компоненты
│   └── src/lib/          # Утилиты и API клиент
├── docs/                 # Документация
└── scripts/             # Скрипты развертывания
```

## 🔄 Интеграция данных

### Общие модели (используются обеими платформами):
- `TravelAgency` - Туристические агентства
- `Tour` - Туры (расширенные для Agency Platform)
- `Media` - Медиафайлы
- `User` - Базовые пользователи Circle

### Специфичные для Agency Platform:
- `AgencyUser` - Пользователи агентств (менеджеры)
- `Client` - CRM клиентов агентств
- `TourSession` - Сессии туров с датами
- `Booking` - Бронирования клиентов
- `CircleRequest` - Заявки из основного Circle

## 🛡️ Безопасность и изоляция

### Row-Level Security:
- Каждое агентство видит только свои данные
- Middleware автоматически фильтрует по `agency`
- Суперадмины Circle имеют доступ ко всем данным

### Роли пользователей:
1. **Суперадмин Circle** - полный доступ
2. **Senior Manager** - полное управление агентством
3. **Manager** - только бронирования и клиенты

## 🔗 API Endpoints

### Аутентификация:
- `POST /api/v1/auth/login/` - Вход
- `POST /api/v1/auth/refresh/` - Обновление токена
- `POST /api/v1/auth/logout/` - Выход

### Основные ресурсы:
- `/api/v1/agencies/` - Агентства
- `/api/v1/clients/` - CRM клиентов
- `/api/v1/tours/` - Туры агентства
- `/api/v1/bookings/` - Бронирования
- `/api/v1/analytics/` - Аналитика

## 🚀 Развертывание

### Development:
```bash
# Быстрый старт
./scripts/setup-dev.sh

# Docker
docker-compose up
```

### Production:
- API: `api.platform.circles.uz`
- Frontend: `platform.circles.uz`
- Общая БД с основным Circle

## 📈 Масштабирование

- Микросервисная архитектура готова к выделению
- Общая БД обеспечивает консистентность
- Redis для кеширования и задач
- Celery для фоновых процессов

---
Создано для Circle Team 🚀