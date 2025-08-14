# Circle Agency Management Platform

## 🏢 Административная панель для туристических агентств

### Описание
Комплексная CRM система для управления туристическими агентствами с функциями:
- Управление клиентами (CRM)
- Создание и управление турами
- Система бронирований
- Аналитика и отчетность
- Интеграция с основной платформой Circle

### Архитектура
```
├── agency-backend/     # Django REST API
├── agency-frontend/    # Next.js Admin Panel (platform.circles.uz)
├── docs/              # Документация
└── scripts/           # Скрипты развертывания
```

### Домены
- **API:** api.platform.circles.uz
- **Admin Panel:** platform.circles.uz

### Технологии
- **Backend:** Django 4.2+ + PostgreSQL + Redis
- **Frontend:** Next.js 14+ + TypeScript + Tailwind CSS
- **Интеграция:** Общая БД с основным Circle проектом

### Статус
🚧 В разработке - MVP Этап 1: Фундамент и архитектура

---
Created by Circle Team 🚀