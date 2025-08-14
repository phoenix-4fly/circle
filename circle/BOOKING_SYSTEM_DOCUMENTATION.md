# 📖 **ПОЛНАЯ ДОКУМЕНТАЦИЯ СИСТЕМЫ БРОНИРОВАНИЯ CIRCLE**

## 🏗️ **АРХИТЕКТУРА СИСТЕМЫ БРОНИРОВАНИЯ**

### 📋 **1. ОБЩИЙ ОБЗОР**

Система бронирования Circle представляет собой комплексное решение для бронирования туров с поддержкой:
- 👥 Многопользовательского бронирования
- 🏢 Интеграции с турагентствами  
- 💰 Расчета цен и применения промокодов
- 🔒 Временной блокировки мест
- 📱 Responsive веб-интерфейса

### 🗄️ **2. МОДЕЛИ ДАННЫХ (Backend)**

#### **🏢 TravelAgency** - Турагентства
```python
class TravelAgency(models.Model):
    name = models.CharField(max_length=255)  # Название агентства
    code = models.CharField(max_length=20, unique=True)  # Уникальный код
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2)  # % комиссии
    is_active = models.BooleanField(default=True)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)
    logo = models.ImageField(upload_to='agency_logos/', blank=True, null=True)
```

#### **👤 CommonClient** - Общая база клиентов
```python
class CommonClient(models.Model):
    phone_number = models.CharField(max_length=20, unique=True)  # Основной ID
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    birth_year = models.PositiveIntegerField()
    source = models.CharField(max_length=20, choices=[
        ('circle', 'Circle Platform'),
        ('agency', 'Travel Agency')
    ])
    circle_user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    created_by_agency = models.ForeignKey(TravelAgency, on_delete=models.SET_NULL, null=True, blank=True)
    blacklisted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
```

#### **📅 TourSession** - Сессии туров
```python
class TourSession(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='sessions')
    start_date = models.DateField()
    end_date = models.DateField()
    max_participants = models.PositiveIntegerField()
    current_bookings = models.PositiveIntegerField(default=0)
    price_adult = models.DecimalField(max_digits=10, decimal_places=2)
    price_child = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    
    @property
    def available_seats(self):
        return max(0, self.max_participants - self.current_bookings)
```

#### **🎫 Booking** - Основная модель бронирования
```python
class Booking(models.Model):
    BOOKING_STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('approved', 'Подтверждено'),
        ('rejected', 'Отклонено'),
        ('paid', 'Оплачено'),
        ('expired', 'Истек срок'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
        ('no_show', 'Не явился'),
        ('cancelled_no_refund', 'Отменено без возврата'),
    ]
    
    booking_uuid = models.UUIDField(default=uuid.uuid4, unique=True)
    session = models.ForeignKey(TourSession, on_delete=models.CASCADE)
    common_client = models.ForeignKey(CommonClient, on_delete=models.CASCADE)  # Главный контакт
    total_participants = models.PositiveIntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=BOOKING_STATUS_CHOICES, default='pending')
    comment = models.TextField(blank=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    expires_at = models.DateTimeField()  # Время истечения брони
    created_at = models.DateTimeField(auto_now_add=True)
```

#### **👥 BookingParticipant** - Участники бронирования
```python
class BookingParticipant(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='participants')
    common_client = models.ForeignKey(CommonClient, on_delete=models.CASCADE)
    
    # Дублированные поля для быстрого доступа
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=20)
    birth_year = models.PositiveIntegerField()
    
    is_main_contact = models.BooleanField(default=False)
    participant_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_child = models.BooleanField(default=False)
```

#### **🔒 BookingReservation** - Временная блокировка мест
```python
class BookingReservation(models.Model):
    session = models.ForeignKey(TourSession, on_delete=models.CASCADE)
    seats_count = models.PositiveIntegerField()
    expires_at = models.DateTimeField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
```

---

## 🚀 **3. API ENDPOINTS**

### **📊 Проверка доступности**
```http
GET /api/v1/bookings/sessions/{session_id}/availability/
Query params: ?seats=2

Response:
{
  "available": true,
  "available_seats": 8,
  "max_participants": 12,
  "current_bookings": 4
}
```

### **🔒 Временная блокировка мест**
```http
POST /api/v1/bookings/reservations/
{
  "session_id": 123,
  "seats": 2
}

Response:
{
  "id": 456,
  "expires_at": "2024-01-15T10:15:00Z",
  "seats_count": 2,
  "message": "Места заблокированы на 15 минут"
}
```

### **🗑️ Освобождение мест**
```http
DELETE /api/v1/bookings/reservations/{reservation_id}/

Response:
{
  "message": "Резервация отменена, места освобождены"
}
```

### **👤 Поиск клиента по телефону**
```http
GET /api/v1/bookings/common-clients/find_by_phone/?phone=+998901234567

Response:
{
  "found": true,
  "first_name": "Иван",
  "last_name": "Иванов",
  "birth_year": 1990,
  "phone_number": "+998901234567",
  "source": "circle",
  "blacklisted": false
}
```

### **💰 Расчет стоимости**
```http
POST /api/v1/bookings/calculate-price/
{
  "session_id": 123,
  "participants": [
    {
      "first_name": "Иван",
      "last_name": "Иванов", 
      "phone_number": "+998901234567",
      "birth_year": 1990
    }
  ],
  "promo_code": "DISCOUNT10",
  "bonus_used": 1000
}

Response:
{
  "total_amount": 450000,
  "discount_amount": 50000,
  "bonus_discount": 1000,
  "final_amount": 399000,
  "participants_breakdown": [...]
}
```

### **🎫 Создание бронирования**
```http
POST /api/v1/bookings/
{
  "session": 123,
  "participants": [
    {
      "first_name": "Иван",
      "last_name": "Иванов",
      "phone_number": "+998901234567", 
      "birth_year": 1990
    }
  ],
  "comment": "Особые пожелания",
  "promo_code": "DISCOUNT10",
  "bonus_used_amount": 1000
}

Response:
{
  "booking_uuid": "123e4567-e89b-12d3-a456-426614174000",
  "status": "pending",
  "total_amount": 399000,
  "expires_at": "2024-01-15T11:00:00Z",
  "message": "Бронирование создано успешно"
}
```

---

## 🎨 **4. FRONTEND КОМПОНЕНТЫ**

### **📋 BookingForm** - Главная форма бронирования
```typescript
interface BookingFormProps {
  session: TourSession;
  tourTitle: string;
  isOpen: boolean;
  onClose: () => void;
  currentUser: User;
}
```

**Функционал:**
- ✅ Автозаполнение данных текущего пользователя
- ✅ Добавление/удаление участников
- ✅ Валидация телефонных номеров
- ✅ Автоматический поиск клиентов в базе
- ✅ Расчет стоимости в реальном времени
- ✅ Применение промокодов и бонусов
- ✅ Временная блокировка мест

### **👥 ParticipantsForm** - Форма участников
```typescript
interface ParticipantsFormProps {
  participants: BookingParticipant[];
  onParticipantsChange: (participants: BookingParticipant[]) => void;
  currentUser: User;
  sessionId: number;
}
```

**Функционал:**
- ✅ Динамическое добавление участников
- ✅ Автоматический поиск по телефону
- ✅ Валидация возраста (взрослый/ребенок)
- ✅ Индикация найденных в базе клиентов

### **💰 PriceCalculator** - Компонент расчета цены
- ✅ Real-time обновление при изменении участников
- ✅ Применение промокодов
- ✅ Расчет детских/взрослых тарифов
- ✅ Отображение скидок и бонусов

---

## 📱 **5. ПОЛЬЗОВАТЕЛЬСКИЙ ИНТЕРФЕЙС**

### **🎯 Страница тура (`/tours/[id]`)**
- 📷 Галерея изображений тура
- 📝 Подробное описание
- 📅 Выбор дат (сессий)
- 👥 Информация о доступных местах
- 💰 Отображение цен
- 🎫 Кнопки бронирования

### **🔐 Логика авторизации**
```typescript
// Проверка авторизации
const [isAuthenticated, setIsAuthenticated] = useState(false);
const [user, setUser] = useState<User | null>(null);

// Кнопки меняются в зависимости от статуса
{!isAuthenticated ? (
  <button onClick={() => router.push('/auth')}>
    🔑 Войти и забронировать
  </button>
) : (
  <button onClick={() => setIsBookingFormOpen(true)}>
    🎯 Забронировать тур
  </button>
)}
```

### **📱 Responsive дизайн**
- 📱 Mobile-first подход
- 🖥️ Адаптация для desktop
- 🎨 Современный UI с Tailwind CSS
- ⚡ Быстрые анимации и переходы

---

## 🔧 **6. ТЕХНИЧЕСКАЯ РЕАЛИЗАЦИЯ**

### **Backend (Django)**
```python
# settings.py
INSTALLED_APPS = [
    'apps.bookings',
    'apps.users', 
    'apps.tours',
    'apps.agencies',
    # ...
]

# URL структура
urlpatterns = [
    path('api/v1/bookings/', include('apps.bookings.urls')),
    path('api/v1/users/', include('apps.users.urls')),
    # ...
]
```

### **Frontend (Next.js + TypeScript)**
```typescript
// API клиент
const API_BASE_URL = 'http://127.0.0.1:8001/api/v1';

// Структура проекта
src/
├── app/
│   ├── tours/[id]/page.tsx     # Страница тура
│   └── auth/page.tsx           # Авторизация
├── components/
│   └── Booking/
│       ├── BookingForm.tsx     # Главная форма
│       └── ParticipantsForm.tsx # Форма участников
└── lib/
    └── api.ts                  # API клиент
```

---

## 🔄 **7. БИЗНЕС-ЛОГИКА**

### **💳 Расчет стоимости**
1. **Базовая цена** = взрослые × цена_взрослого + дети × цена_детского
2. **Применение промокода** (если есть)
3. **Вычет бонусов** (если используются)
4. **Итоговая сумма** = базовая - скидки - бонусы

### **🔒 Система резервации**
1. **Проверка доступности** мест
2. **Временная блокировка** на 15 минут
3. **Создание бронирования** или **освобождение мест**
4. **Автоматическое истечение** неоплаченных броней

### **👥 Управление клиентами**
1. **Поиск по телефону** в общей базе
2. **Автоматическое создание** новых клиентов
3. **Связывание** с пользователями Circle
4. **Поддержка агентских** клиентов

---

## 🚨 **8. ИЗВЕСТНЫЕ ПРОБЛЕМЫ И ОГРАНИЧЕНИЯ**

### **🔴 Текущие проблемы:**
1. **Авторизация на фронтенде** - иногда не обновляется состояние после входа
2. **API endpoint** - был неправильный `/auth/me/` вместо `/users/me/`
3. **События авторизации** - не всегда срабатывают между компонентами

### **⚠️ Ограничения:**
1. **Одновременные бронирования** - возможны race conditions
2. **Платежная интеграция** - еще не реализована
3. **Email уведомления** - в разработке
4. **SMS подтверждения** - планируется

---

## 🎯 **9. ПЛАН ДАЛЬНЕЙШЕГО РАЗВИТИЯ**

### **🔧 Краткосрочные задачи:**
- [ ] Исправить проблемы авторизации
- [ ] Добавить email уведомления
- [ ] Интегрировать платежную систему
- [ ] Реализовать SMS подтверждения

### **🚀 Долгосрочные цели:**
- [ ] Мобильное приложение
- [ ] Advanced аналитика для агентств
- [ ] Интеграция с внешними системами
- [ ] Автоматизация workflow

---

## 📞 **10. КОНТАКТЫ И ПОДДЕРЖКА**

### **🔧 Техническая документация:**
- Backend API: `/swagger/` и `/redoc/`
- База данных: PostgreSQL схема
- Frontend: TypeScript типы в `/src/lib/api.ts`

### **🗄️ Файловая структура:**
```
CIRCLE/
├── circle-backend/           # Django backend
│   ├── apps/bookings/       # Система бронирования
│   ├── apps/users/          # Пользователи
│   └── apps/tours/          # Туры и сессии
└── circle-frontend/         # Next.js frontend
    ├── src/app/tours/       # Страницы туров
    └── src/components/      # Компоненты UI
```

---

## 🔍 **11. ДЕТАЛЬНЫЙ РАЗБОР КОМПОНЕНТОВ**

### **📂 Backend Apps**

#### **apps/bookings/ - Система бронирования**
```
bookings/
├── models.py           # Модели данных
├── api.py             # API ViewSets
├── serializers.py     # Сериализаторы DRF
├── admin.py           # Django Admin
├── urls.py            # URL маршруты
└── migrations/        # Миграции БД
```

#### **apps/tours/ - Туры и сессии**
```
tours/
├── models.py          # Tour, TourSession
├── api.py             # CRUD операции
├── serializers.py     # Сериализация туров
└── fixtures/          # Тестовые данные
```

#### **apps/users/ - Пользователи**
```
users/
├── models.py          # User, CommonClient
├── api.py             # Профили и auth
├── serializers.py     # User сериализаторы
└── fixtures/          # Demo пользователи
```

### **🎨 Frontend Structure**

#### **src/components/Booking/ - Компоненты бронирования**
```typescript
// BookingForm.tsx - Главная форма
const BookingForm: React.FC<BookingFormProps> = ({
  session,
  tourTitle,
  isOpen,
  onClose,
  currentUser
}) => {
  // Состояние формы
  const [participants, setParticipants] = useState<BookingParticipant[]>([]);
  const [reservation, setReservation] = useState<any>(null);
  const [totalPrice, setTotalPrice] = useState(0);
  
  // Логика бронирования
  const handleSubmit = async () => {
    // 1. Создать резервацию мест
    // 2. Рассчитать стоимость
    // 3. Создать бронирование
    // 4. Освободить резервацию
  };
};

// ParticipantsForm.tsx - Управление участниками
const ParticipantsForm: React.FC<ParticipantsFormProps> = ({
  participants,
  onParticipantsChange,
  currentUser,
  sessionId
}) => {
  // Автопоиск клиентов
  const searchClient = async (phone: string) => {
    const result = await apiClient.findClientByPhone(phone);
    if (result.found) {
      // Автозаполнение данных
    }
  };
};
```

#### **src/lib/api.ts - API клиент**
```typescript
class ApiClient {
  // Бронирования
  async createBooking(data: CreateBookingRequest): Promise<Booking> {
    return httpClient.post('/bookings/', data);
  }
  
  async calculatePrice(data: PriceCalculationRequest): Promise<PriceBreakdown> {
    return httpClient.post('/bookings/calculate-price/', data);
  }
  
  async createReservation(data: BookingAvailabilityRequest): Promise<Reservation> {
    return httpClient.post('/bookings/reservations/', data);
  }
  
  async findClientByPhone(phone: string): Promise<ClientSearchResult> {
    return httpClient.get(`/bookings/common-clients/find_by_phone/?phone=${encodeURIComponent(phone)}`);
  }
  
  // Туры
  async getTour(id: number): Promise<Tour> {
    return httpClient.get(`/tours/${id}/`);
  }
  
  // Пользователи
  async getMe(): Promise<User> {
    return httpClient.get('/users/me/');
  }
}
```

---

## 🔧 **12. КОНФИГУРАЦИЯ И ДЕПЛОЙ**

### **Environment Variables**
```bash
# Backend (.env)
DEBUG=True
DATABASE_URL=postgresql://user:pass@localhost:5432/circle
SECRET_KEY=your-secret-key
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Frontend (.env.local)
NEXT_PUBLIC_API_URL=http://127.0.0.1:8001/api/v1
NEXT_PUBLIC_TELEGRAM_BOT_USERNAME=your_bot
```

### **Docker Setup**
```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: ./circle-backend
    ports:
      - "8001:8001"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/circle
    depends_on:
      - db
      
  frontend:
    build: ./circle-frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8001/api/v1
      
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: circle
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
```

### **Production Deployment**
```bash
# Backend
python manage.py collectstatic
python manage.py migrate
gunicorn circle.wsgi:application

# Frontend
npm run build
npm start
```

---

## 🧪 **13. ТЕСТИРОВАНИЕ**

### **Backend Tests**
```python
# tests/test_booking_api.py
class BookingAPITest(APITestCase):
    def test_create_booking(self):
        """Тест создания бронирования"""
        data = {
            'session': self.session.id,
            'participants': [
                {
                    'first_name': 'Test',
                    'last_name': 'User',
                    'phone_number': '+998901234567',
                    'birth_year': 1990
                }
            ]
        }
        response = self.client.post('/api/v1/bookings/', data, format='json')
        self.assertEqual(response.status_code, 201)
        
    def test_price_calculation(self):
        """Тест расчета стоимости"""
        # Тестирование логики цен
        pass
        
    def test_seat_reservation(self):
        """Тест резервации мест"""
        # Тестирование блокировки мест
        pass
```

### **Frontend Tests**
```typescript
// __tests__/BookingForm.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import BookingForm from '@/components/Booking/BookingForm';

describe('BookingForm', () => {
  test('renders booking form', () => {
    render(<BookingForm {...props} />);
    expect(screen.getByText('Бронирование тура')).toBeInTheDocument();
  });
  
  test('adds participant', () => {
    render(<BookingForm {...props} />);
    fireEvent.click(screen.getByText('+ Добавить участника'));
    expect(screen.getAllByText('Участник')).toHaveLength(2);
  });
});
```

---

## 📊 **14. МЕТРИКИ И АНАЛИТИКА**

### **Ключевые метрики:**
- 📈 **Conversion Rate** - % завершенных бронирований
- ⏱️ **Время бронирования** - среднее время заполнения формы
- 💰 **Средний чек** - средняя стоимость бронирования
- 🔄 **Отказы** - % незавершенных бронирований

### **Технические метрики:**
- 🚀 **API Response Time** - время ответа API
- 💾 **Database Performance** - производительность БД
- 📱 **Frontend Performance** - метрики загрузки
- 🔒 **Error Rate** - частота ошибок

### **Логирование:**
```python
# Backend logging
import logging
logger = logging.getLogger(__name__)

def create_booking(request):
    logger.info(f"Creating booking for user {request.user.id}")
    try:
        # Логика бронирования
        logger.info(f"Booking created successfully: {booking.id}")
    except Exception as e:
        logger.error(f"Booking creation failed: {str(e)}")
```

---

## 🎊 **ЗАКЛЮЧЕНИЕ**

Система бронирования Circle представляет собой полнофункциональное решение для онлайн-бронирования туров с поддержкой сложных бизнес-процессов, интеграции с турагентствами и современным пользовательским интерфейсом. 

### **🏆 Ключевые достижения:**
- ✅ **Полнофункциональная система бронирования**
- ✅ **Интеграция с турагентствами**
- ✅ **Современный responsive UI**
- ✅ **Robust backend API**
- ✅ **Система резервации мест**
- ✅ **Управление клиентской базой**

### **🔧 Технический стек:**
- **Backend:** Django, Django REST Framework, PostgreSQL
- **Frontend:** Next.js, TypeScript, Tailwind CSS
- **Deployment:** Docker, Nginx
- **API:** RESTful API с полной документацией

### **📈 Масштабируемость:**
Архитектура построена на принципах масштабируемости и расширяемости, что позволяет легко добавлять новые функции и интеграции в будущем.

**Статус: ⚡ В активной разработке**  
**Готовность: 🎯 MVP готов, идет полировка**  
**Дата последнего обновления: 11.08.2025**

---

*Этот документ является живой документацией и обновляется по мере развития системы.*
