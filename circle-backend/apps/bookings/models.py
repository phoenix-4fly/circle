from django.db import models
from django.utils import timezone
import uuid

from apps.users.models import User
from apps.tours.models import Tour, TourSession, PromoCode


class BookingSource(models.Model):
    """
    Источники бронирований для трекинга и аналитики.
    Поддерживает Circle App, Agency Platform, внешние API и партнерские платформы.
    """
    SOURCE_TYPES = [
        ('circle_app', 'Circle App'),
        ('agency_platform', 'Agency Platform'),
        ('external_api', 'External API'),
        ('partner_platform', 'Partner Platform'),
    ]
    
    name = models.CharField(
        max_length=100, 
        help_text="Название источника (например, 'Aviasales', 'Booking.com')"
    )
    source_type = models.CharField(
        max_length=20, 
        choices=SOURCE_TYPES,
        help_text="Тип источника бронирования"
    )
    api_key = models.CharField(
        max_length=255, 
        blank=True,
        help_text="API ключ для внешних интеграций"
    )
    webhook_url = models.URLField(
        blank=True,
        help_text="URL для отправки уведомлений о изменении статуса"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Активен ли источник для приема заявок"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Источник бронирования"
        verbose_name_plural = "Источники бронирований"
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_source_type_display()})"


class Booking(models.Model):
    STATUS_CHOICES = [
        ("requested", "Заявка отправлена"),
        ("approved", "Подтверждена менеджером"),
        ("paid", "Оплачено"),
        ("cancelled", "Отменена"),
        ("expired", "Просрочена"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="bookings",
        help_text="Кто сделал бронирование"
    )
    tour = models.ForeignKey(
        Tour,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="bookings"
    )
    session = models.ForeignKey(
        TourSession,
        on_delete=models.CASCADE,
        related_name="bookings"
    )
    seats_reserved = models.PositiveIntegerField(default=1)
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Базовая цена до всех скидок"
    )
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Общая скидка (акция+промокод)"
    )
    bonus_used_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Сумма использованных бонусов"
    )
    final_price_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Финальная сумма, оплаченная картой"
    )

    promo_code = models.ForeignKey(
        PromoCode,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bookings',
        help_text="Промокод, использованный при брони"
    )

    referral_partner = models.ForeignKey(
        'referrals.ReferralPartner',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referred_bookings',
        help_text="Партнёр, который привёл этого пользователя"
    )

    selected_transport = models.CharField(max_length=100, blank=True)
    selected_accommodation = models.CharField(max_length=100, blank=True)
    comment = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="requested"
    )
    # Дополнительные поля для Agency Platform
    booking_number = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Номер бронирования',
        help_text='Уникальный номер для клиентов агентства'
    )
    agency_client = models.ForeignKey(
        'users.AgencyClient',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bookings',
        verbose_name='Клиент агентства',
        help_text='Связь с клиентом агентства (если бронирование через Agency Platform)'
    )
    contact_phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Контактный телефон'
    )
    contact_email = models.EmailField(
        blank=True,
        verbose_name='Контактный email'
    )
    created_by_agency_user = models.ForeignKey(
        'users.AgencyUserProfile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_bookings',
        verbose_name='Создано пользователем агентства'
    )
    
    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_bookings"
    )
    expires_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.TextField(blank=True)
    
    # НОВЫЕ ПОЛЯ ДЛЯ МАСШТАБИРУЕМОСТИ И ВНЕШНИХ ИНТЕГРАЦИЙ
    booking_source = models.ForeignKey(
        BookingSource, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        help_text="Источник бронирования (Circle, Agency, External API)"
    )
    external_reference = models.CharField(
        max_length=255, 
        blank=True,
        help_text="ID во внешней системе"
    )
    
    # УПРОЩЕННОЕ ЦЕНООБРАЗОВАНИЕ (БЕЗ ДЕТСКИХ СКИДОК)
    total_participants = models.PositiveIntegerField(
        default=0,
        help_text="Общее количество участников"
    )
    total_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text="Общая стоимость для всех участников"
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Booking"
        verbose_name_plural = "Bookings"

    def __str__(self):
        return f"{self.user.username} → {self.session.tour.title} on {self.session.date_start} ({self.status})"

    def is_expired(self):
        return self.expires_at and timezone.now() > self.expires_at

    def calculate_final_price(self):
        """
        Упрощенный метод расчёта цены без детских скидок:
        1. Подсчет всех участников
        2. Единая цена для всех
        3. Применение промокодов и скидок
        4. Вычет бонусов
        = итоговая сумма к оплате
        """
        from decimal import Decimal
        
        base_price = self.session.get_effective_price()
        
        # Подсчитываем общее количество участников
        if hasattr(self, 'participants') and self.participants.exists():
            self.total_participants = self.participants.count()
        else:
            self.total_participants = self.seats_reserved

        # Рассчитываем общую стоимость (единая цена для всех)
        self.total_amount = self.total_participants * base_price
        self.base_price = self.total_amount

        # Применяем общие скидки (промокоды, акции)
        discount = Decimal('0')
        if self.promo_code:
            discount += self.promo_code.calculate_discount(self.total_amount)

        # Применяем скидки сессии (если есть)
        if hasattr(self.session, 'discount_amount') and self.session.discount_amount:
            discount += Decimal(str(self.session.discount_amount))

        # Итоговые расчеты
        self.discount_amount = discount
        
        final_price = self.total_amount - discount - self.bonus_used_amount
        self.final_price_paid = max(final_price, Decimal('0'))
        
        # Обновляем общее количество мест
        self.seats_reserved = self.total_participants
        
        return self.final_price_paid

    def calculate_detailed_pricing(self):
        """
        Детальный расчет цены с возвратом подробной информации.
        Используется для API ответов с детализацией.
        """
        from decimal import Decimal
        
        # Основной расчет
        final_price = self.calculate_final_price()
        
        return {
            'base_price_per_person': float(self.session.get_effective_price()),
            'total_participants': self.total_participants,
            'total_amount': float(self.total_amount),
            'total_discount': float(self.discount_amount),
            'bonus_used': float(self.bonus_used_amount),
            'final_price': float(final_price),
            'participants_breakdown': [
                {
                    'name': p.full_name,
                    'age': p.current_age,
                    'phone': p.phone_number if p.has_phone else 'Без телефона',
                    'ticket_status': p.get_ticket_delivery_status_display()
                }
                for p in self.participants.all()
            ] if hasattr(self, 'participants') else []
        }

    def generate_booking_number(self):
        """Генерация уникального номера бронирования для Agency Platform"""
        if not self.booking_number:
            import random
            import string
            today = timezone.now()
            date_part = today.strftime("%Y%m%d")
            random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
            return f"BK{date_part}{random_part}"
        return self.booking_number

    def save(self, *args, **kwargs):
        # Автоматическая генерация номера бронирования для Agency Platform
        if not self.booking_number and (self.agency_client or self.created_by_agency_user):
            self.booking_number = self.generate_booking_number()
        super().save(*args, **kwargs)


# НОВАЯ МОДЕЛЬ ДЛЯ ЗАЯВОК ИЗ CIRCLE
class CircleRequest(models.Model):
    """
    Заявки из основной платформы Circle для Agency Platform
    """
    
    REQUEST_STATUSES = [
        ('pending', 'Ожидает рассмотрения'),
        ('accepted', 'Принята'),
        ('rejected', 'Отклонена'),
        ('expired', 'Истекла'),
    ]
    
    # Связь с агентством
    agency = models.ForeignKey(
        'agencies.TravelAgency',
        on_delete=models.CASCADE,
        related_name='circle_requests',
        verbose_name='Агентство'
    )
    
    # Информация из Circle
    circle_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='circle_requests',
        verbose_name='Пользователь Circle'
    )
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='circle_requests',
        verbose_name='Тур'
    )
    session = models.ForeignKey(
        TourSession,
        on_delete=models.CASCADE,
        related_name='circle_requests',
        verbose_name='Сессия тура'
    )
    
    # Данные заявки
    participants_count = models.PositiveIntegerField(default=1, verbose_name='Количество участников')
    special_requirements = models.TextField(blank=True, verbose_name='Особые требования')
    
    # Статус заявки
    status = models.CharField(
        max_length=20,
        choices=REQUEST_STATUSES,
        default='pending',
        verbose_name='Статус заявки'
    )
    response_message = models.TextField(blank=True, verbose_name='Сообщение ответа')
    
    # Обработчик
    handled_by = models.ForeignKey(
        'users.AgencyUserProfile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='handled_requests',
        verbose_name='Обработано пользователем'
    )
    
    # Создано бронирование
    created_booking = models.OneToOneField(
        Booking,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='circle_request',
        verbose_name='Созданное бронирование'
    )
    
    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True)
    handled_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(verbose_name='Истекает')

    class Meta:
        verbose_name = 'Заявка из Circle'
        verbose_name_plural = 'Заявки из Circle'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['agency', 'status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Заявка от {self.circle_user.full_name} на {self.tour.title}"

    def accept_request(self, handled_by, message=""):
        """Принять заявку"""
        self.status = 'accepted'
        self.handled_by = handled_by
        self.handled_at = timezone.now()
        if message:
            self.response_message = message
        self.save(update_fields=['status', 'handled_by', 'handled_at', 'response_message'])

    def reject_request(self, handled_by, reason=""):
        """Отклонить заявку"""
        self.status = 'rejected'
        self.handled_by = handled_by
        self.handled_at = timezone.now()
        if reason:
            self.response_message = reason
        self.save(update_fields=['status', 'handled_by', 'handled_at', 'response_message'])


# ===== НОВЫЕ МОДЕЛИ ДЛЯ МАСШТАБИРУЕМОЙ СИСТЕМЫ БРОНИРОВАНИЯ =====

class BookingParticipant(models.Model):
    """
    Участники бронирования с поддержкой доставки билетов и связи с общей базой клиентов.
    """
    TICKET_DELIVERY_STATUS = [
        ('pending', 'Ожидает'),
        ('telegram_sent', 'Отправлено в Telegram'),
        ('sms_sent', 'SMS отправлено'),
        ('delivered', 'Доставлено'),
        ('failed', 'Ошибка')
    ]
    
    booking = models.ForeignKey(
        Booking, 
        on_delete=models.CASCADE, 
        related_name='participants',
        help_text="Бронирование, к которому относится участник"
    )
    
    # Основная информация участника
    first_name = models.CharField(
        max_length=100, 
        help_text="Имя участника"
    )
    last_name = models.CharField(
        max_length=100, 
        help_text="Фамилия участника"
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        help_text="Номер телефона участника (может быть пустым)"
    )
    birth_year = models.PositiveIntegerField(
        help_text="Год рождения участника"
    )
    has_phone = models.BooleanField(
        default=True,
        help_text="Есть ли у участника номер телефона"
    )
    
    # Поля для доставки билетов
    ticket_delivery_status = models.CharField(
        max_length=20,
        choices=TICKET_DELIVERY_STATUS,
        default='pending',
        help_text="Статус доставки билета"
    )
    unique_ticket_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        help_text="Уникальный токен для доступа к билету"
    )
    sms_attempts = models.PositiveIntegerField(
        default=0,
        help_text="Количество попыток отправки SMS"
    )
    telegram_delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Время доставки в Telegram"
    )
    sms_delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Время отправки SMS"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Участник бронирования"
        verbose_name_plural = "Участники бронирования"
        ordering = ['booking', 'last_name', 'first_name']

    def __str__(self):
        phone_info = f" ({self.phone_number})" if self.has_phone else " (без телефона)"
        return f"{self.first_name} {self.last_name}{phone_info}"

    @property
    def current_age(self):
        """Текущий возраст участника"""
        return timezone.now().year - self.birth_year

    @property
    def full_name(self):
        """Полное имя участника"""
        return f"{self.first_name} {self.last_name}"

    def generate_ticket_access_url(self):
        """Генерирует ссылку для доступа к билету через Telegram бот"""
        # Включаем номер телефона в ссылку для связывания аккаунтов
        if self.has_phone and self.phone_number:
            # URL с телефоном для связывания: t.me/bot?start=ticket_TOKEN_phone_998901234567
            clean_phone = self.phone_number.replace('+', '').replace(' ', '')
            return f"t.me/circletravelbot?start=ticket_{self.unique_ticket_token}_phone_{clean_phone}"
        else:
            # Обычная ссылка без телефона
            return f"t.me/circletravelbot?start=ticket_{self.unique_ticket_token}"

    def save(self, *args, **kwargs):
        """Автоматически обновляет поле has_phone при сохранении"""
        # Определяем есть ли номер телефона
        self.has_phone = bool(self.phone_number and self.phone_number.strip())
        
        super().save(*args, **kwargs)


class BookingReservation(models.Model):
    """
    Временное удержание мест для предотвращения конфликтов при одновременном бронировании.
    Резервация автоматически истекает через определенное время.
    """
    session = models.ForeignKey(
        'tours.TourSession', 
        on_delete=models.CASCADE, 
        related_name='reservations',
        help_text="Сессия тура для которой резервируются места"
    )
    seats_count = models.PositiveIntegerField(
        help_text="Количество резервируемых мест"
    )
    
    # Источник резервации (один из вариантов)
    reserved_by_user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        help_text="Пользователь Circle, который резервирует места"
    )
    reserved_by_source = models.ForeignKey(
        BookingSource, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        help_text="Внешний источник, который резервирует места"
    )
    external_reference = models.CharField(
        max_length=255, 
        blank=True,
        help_text="Внешний ID резервации (для внешних API)"
    )
    
    # Временные рамки
    reserved_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Время создания резервации"
    )
    expires_at = models.DateTimeField(
        help_text="Время истечения резервации"
    )
    
    # Связь с итоговым бронированием
    converted_to_booking = models.OneToOneField(
        Booking, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='source_reservation',
        help_text="Бронирование, созданное из этой резервации"
    )

    class Meta:
        verbose_name = "Резервация мест"
        verbose_name_plural = "Резервации мест"
        ordering = ['-reserved_at']
        indexes = [
            models.Index(fields=['session', 'expires_at']),
            models.Index(fields=['expires_at']),
        ]

    def __str__(self):
        source = self.reserved_by_user or self.reserved_by_source or 'Unknown'
        return f"Резервация {self.seats_count} мест для {source} до {self.expires_at}"

    @property
    def is_expired(self):
        """Проверяет, истекла ли резервация"""
        return timezone.now() > self.expires_at

    @property
    def is_converted(self):
        """Проверяет, была ли резервация конвертирована в бронирование"""
        return self.converted_to_booking is not None

    def release_reservation(self):
        """Освобождает резервацию (возвращает места в доступные)"""
        if not self.is_converted:
            # Возвращаем места в доступные
            self.session.available_seats += self.seats_count
            self.session.save()
            
            # Удаляем резервацию
            self.delete()

    @classmethod
    def cleanup_expired(cls):
        """Очищает истекшие резервации (для выполнения в celery task)"""
        expired_reservations = cls.objects.filter(
            expires_at__lt=timezone.now(),
            converted_to_booking__isnull=True
        )
        
        for reservation in expired_reservations:
            reservation.release_reservation()


class ExternalBookingRequest(models.Model):
    """
    Заявки из внешних источников с гибкой структурой данных.
    Поддерживает любые внешние API через JSON поля.
    """
    REQUEST_STATUSES = [
        ('pending', 'Ожидает обработки'),
        ('processing', 'В обработке'),
        ('confirmed', 'Подтверждена'),
        ('rejected', 'Отклонена'),
        ('expired', 'Истекла'),
        ('error', 'Ошибка обработки'),
    ]
    
    source = models.ForeignKey(
        BookingSource, 
        on_delete=models.CASCADE,
        help_text="Источник внешней заявки"
    )
    external_id = models.CharField(
        max_length=255,
        help_text="Уникальный ID заявки во внешней системе"
    )
    
    # Данные заявки (JSON для гибкости)
    request_data = models.JSONField(
        help_text="Исходные данные заявки от внешнего API"
    )
    
    # Маппинг на наши модели
    tour_session = models.ForeignKey(
        'tours.TourSession', 
        on_delete=models.CASCADE,
        help_text="Сессия тура для бронирования"
    )
    participants_data = models.JSONField(
        default=list,
        help_text="Данные участников в формате JSON"
    )
    
    # Результат обработки
    created_booking = models.OneToOneField(
        Booking, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='external_request',
        help_text="Созданное бронирование"
    )
    
    # Статус и временные метки
    status = models.CharField(
        max_length=20, 
        choices=REQUEST_STATUSES,
        default='pending',
        help_text="Статус обработки заявки"
    )
    error_message = models.TextField(
        blank=True,
        help_text="Сообщение об ошибке (если есть)"
    )
    
    processed_at = models.DateTimeField(
        null=True, 
        blank=True,
        help_text="Время обработки заявки"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Внешняя заявка"
        verbose_name_plural = "Внешние заявки"
        ordering = ['-created_at']
        unique_together = ['source', 'external_id']
        indexes = [
            models.Index(fields=['source', 'status']),
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        return f"Заявка {self.external_id} от {self.source.name} ({self.get_status_display()})"


# ===== МОДЕЛИ ДЛЯ ОГРАНИЧЕНИЙ И БЕЗОПАСНОСТИ =====

class BookingRateLimit(models.Model):
    """
    Ограничения на количество бронирований для предотвращения спама
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        help_text="Пользователь"
    )
    bookings_count = models.PositiveIntegerField(
        default=1,
        help_text="Количество бронирований в текущем часе"
    )
    hour_start = models.DateTimeField(
        auto_now_add=True,
        help_text="Начало отсчета часа"
    )
    
    class Meta:
        verbose_name = "Ограничение бронирований"
        verbose_name_plural = "Ограничения бронирований"
        indexes = [
            models.Index(fields=['user', 'hour_start']),
        ]
    
    def __str__(self):
        return f"{self.user.username}: {self.bookings_count} бронирований с {self.hour_start}"
    
    @classmethod
    def can_book(cls, user):
        """Проверка возможности создания нового бронирования (лимит 3 в час)"""
        from django.utils import timezone
        from datetime import timedelta
        
        hour_ago = timezone.now() - timedelta(hours=1)
        
        # Удаляем старые записи
        cls.objects.filter(hour_start__lt=hour_ago).delete()
        
        # Подсчитываем текущие бронирования
        current_hour_bookings = cls.objects.filter(
            user=user,
            hour_start__gte=hour_ago
        ).aggregate(
            total=models.Sum('bookings_count')
        )['total'] or 0
        
        return current_hour_bookings < 3
    
    @classmethod
    def record_booking(cls, user):
        """Записывает новое бронирование в статистику"""
        from django.utils import timezone
        from datetime import timedelta
        
        hour_ago = timezone.now() - timedelta(hours=1)
        
        # Попытка найти запись за текущий час
        rate_limit, created = cls.objects.get_or_create(
            user=user,
            hour_start__gte=hour_ago,
            defaults={'bookings_count': 1}
        )
        
        if not created:
            rate_limit.bookings_count += 1
            rate_limit.save()


class PhoneBlacklist(models.Model):
    """
    Черный список номеров телефонов для предотвращения спама
    """
    phone_number = models.CharField(
        max_length=20,
        unique=True,
        help_text="Номер телефона в международном формате"
    )
    reason = models.TextField(
        help_text="Причина добавления в черный список"
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Кто добавил номер в черный список"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Активен ли запрет"
    )
    
    class Meta:
        verbose_name = "Заблокированный номер"
        verbose_name_plural = "Черный список номеров"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['phone_number', 'is_active']),
        ]
    
    def __str__(self):
        status = "Активен" if self.is_active else "Неактивен"
        return f"{self.phone_number} ({status})"
    
    @classmethod
    def is_blacklisted(cls, phone_number):
        """Проверка находится ли номер в черном списке"""
        return cls.objects.filter(
            phone_number=phone_number,
            is_active=True
        ).exists()


# ===== МОДЕЛЬ ДЛЯ ОБЩЕЙ БАЗЫ КЛИЕНТОВ =====

class CommonClient(models.Model):
    """
    Общая база клиентов всех агентств для предотвращения дублирования
    и обеспечения единой системы поиска
    """
    SOURCE_CHOICES = [
        ('circle', 'Circle App'),
        ('agency', 'Турагентство'),
    ]
    
    # Основная информация
    phone_number = models.CharField(
        max_length=20,
        unique=True,
        help_text="Номер телефона - уникальный идентификатор"
    )
    first_name = models.CharField(
        max_length=100,
        help_text="Имя клиента"
    )
    last_name = models.CharField(
        max_length=100,
        help_text="Фамилия клиента"
    )
    birth_year = models.PositiveIntegerField(
        help_text="Год рождения"
    )
    
    # Источник и связи
    source = models.CharField(
        max_length=10,
        choices=SOURCE_CHOICES,
        help_text="Откуда клиент: Circle или агентство"
    )
    circle_user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='common_client',
        help_text="Связь с пользователем Circle (если есть)"
    )
    created_by_agency = models.ForeignKey(
        'agencies.TravelAgency',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Агентство, которое первым добавило клиента"
    )
    
    # Дополнительная информация
    is_blacklisted = models.BooleanField(
        default=False,
        help_text="Заблокирован ли клиент"
    )
    blacklist_reason = models.TextField(
        blank=True,
        help_text="Причина блокировки"
    )
    
    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Общий клиент"
        verbose_name_plural = "Общая база клиентов"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['phone_number']),
            models.Index(fields=['source']),
            models.Index(fields=['is_blacklisted']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.phone_number})"
    
    @property
    def full_name(self):
        """Полное имя клиента"""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def current_age(self):
        """Текущий возраст клиента"""
        return timezone.now().year - self.birth_year
    
    @classmethod
    def find_by_phone(cls, phone_number):
        """Поиск клиента по номеру телефона"""
        try:
            return cls.objects.get(phone_number=phone_number)
        except cls.DoesNotExist:
            return None
    
    def get_suggested_data(self):
        """Возвращает данные для автозаполнения формы"""
        return {
            'first_name': self.first_name,
            'last_name': self.last_name,
            'birth_year': self.birth_year,
            'phone_number': self.phone_number,
            'source': self.source,
            'found': True
        }