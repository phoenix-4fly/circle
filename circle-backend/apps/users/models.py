from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class Sphere(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Specialization(models.Model):
    sphere = models.ForeignKey(Sphere, on_delete=models.CASCADE, related_name="specializations")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# Новые модели для предпочтений путешествий
class TravelStyle(models.Model):
    """Стили отдыха"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Название иконки")
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Travel Style"
        verbose_name_plural = "Travel Styles"
        ordering = ['name']

    def __str__(self):
        return self.name


class TravelLocation(models.Model):
    """Локации для путешествий"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Название иконки")
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Travel Location"
        verbose_name_plural = "Travel Locations"
        ordering = ['name']

    def __str__(self):
        return self.name


class TripDuration(models.Model):
    """Форматы поездок по длительности"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Название иконки")
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Trip Duration"
        verbose_name_plural = "Trip Durations"
        ordering = ['name']

    def __str__(self):
        return self.name


class User(AbstractUser):
    GENDER_CHOICES = [
        ('M', 'Мужчина'),
        ('F', 'Женщина'),
        ('O', 'Предпочитаю не указывать'),
    ]

    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True,
        help_text="Фото профиля. Может быть загружено из Telegram или самим пользователем."
    )
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        blank=True,
        null=True,
        help_text="Пол пользователя для персонализации контента и аналитики"
    )
    sphere = models.ForeignKey(
        Sphere,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Основная сфера деятельности пользователя."
    )
    specialization = models.ForeignKey(
        Specialization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Специализация внутри сферы."
    )
    bio = models.TextField(
        blank=True,
        help_text="Биография или информация о себе."
    )
    interests = models.TextField(
        blank=True,
        help_text="Интересы и хобби."
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Номер телефона для связи (запрашивается в WebApp)"
    )
    telegram_id = models.BigIntegerField(
        unique=True,
        null=True,
        blank=True,
        help_text="Уникальный Telegram ID для отправки сообщений через бот."
    )
    birth_year = models.PositiveIntegerField(
        help_text="Год рождения пользователя (обязательное поле для бронирований)"
    )
    last_online = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Время последней активности пользователя"
    )
    
    # Новые поля для предпочтений путешествий
    preferred_travel_styles = models.ManyToManyField(
        TravelStyle,
        blank=True,
        related_name="users",
        help_text="Предпочитаемые стили отдыха"
    )
    preferred_travel_locations = models.ManyToManyField(
        TravelLocation,
        blank=True,
        related_name="users",
        help_text="Предпочитаемые локации"
    )
    preferred_trip_durations = models.ManyToManyField(
        TripDuration,
        blank=True,
        related_name="users",
        help_text="Предпочитаемые форматы поездок"
    )
    
    # Поля для отслеживания процесса onboarding
    onboarding_completed = models.BooleanField(
        default=False,
        help_text="Завершен ли процесс первичной настройки профиля"
    )
    sphere_selected = models.BooleanField(
        default=False,
        help_text="Выбрана ли сфера деятельности"
    )
    preferences_selected = models.BooleanField(
        default=False,
        help_text="Выбраны ли предпочтения путешествий"
    )

    # Connections / Friends
    connections = models.ManyToManyField(
        "self",
        symmetrical=True,
        blank=True,
        help_text="Пользователи, с которыми этот пользователь связан (через совместные поездки)"
    )

    def __str__(self):
        return self.full_name or self.username

    def get_gender_display_short(self):
        """Короткое отображение пола для UI"""
        gender_map = {'M': '♂', 'F': '♀', 'O': '○'}
        return gender_map.get(self.gender, '')

    @property
    def full_name(self):
        """Полное имя пользователя"""
        return f"{self.first_name} {self.last_name}".strip() or self.username

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"


# НОВАЯ МОДЕЛЬ ДЛЯ AGENCY PLATFORM
class AgencyUserProfile(models.Model):
    """
    Профиль пользователя агентства (расширение User для Agency Platform)
    """
    
    USER_ROLES = [
        ('senior_manager', 'Старший менеджер'),
        ('manager', 'Менеджер'),
    ]
    
    # Связь с основным пользователем
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='agency_profile',
        verbose_name='Пользователь'
    )
    
    # Связь с агентством
    agency = models.ForeignKey(
        'agencies.TravelAgency',
        on_delete=models.CASCADE,
        related_name='agency_users',
        verbose_name='Агентство'
    )
    
    # Роль в агентстве
    role = models.CharField(
        max_length=20,
        choices=USER_ROLES,
        default='manager',
        verbose_name='Роль в агентстве'
    )
    
    # Дополнительная информация
    position = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Должность'
    )
    
    # Telegram интеграция для уведомлений
    telegram_chat_id = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Telegram Chat ID'
    )
    
    # Настройки уведомлений
    notifications_email = models.BooleanField(
        default=True,
        verbose_name='Email уведомления'
    )
    notifications_telegram = models.BooleanField(
        default=True,
        verbose_name='Telegram уведомления'
    )
    
    # Рабочие настройки
    working_hours_start = models.TimeField(
        null=True,
        blank=True,
        verbose_name='Начало рабочего дня'
    )
    working_hours_end = models.TimeField(
        null=True,
        blank=True,
        verbose_name='Конец рабочего дня'
    )
    
    # Статусы
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активен в агентстве'
    )
    
    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Профиль пользователя агентства'
        verbose_name_plural = 'Профили пользователей агентств'
        constraints = [
            # Один senior_manager на агентство
            models.UniqueConstraint(
                fields=['agency'],
                condition=models.Q(role='senior_manager'),
                name='unique_senior_manager_per_agency'
            )
        ]
        indexes = [
            models.Index(fields=['agency', 'role']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.user.full_name} ({self.agency.name})"

    def can_manage_tours(self):
        """Может ли управлять турами"""
        return self.role == 'senior_manager'

    def can_view_analytics(self):
        """Может ли просматривать аналитику"""
        return self.role == 'senior_manager'

    def update_last_activity(self):
        """Обновить время последней активности"""
        from django.utils import timezone
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])


# МОДЕЛЬ КЛИЕНТОВ ДЛЯ AGENCY PLATFORM
class AgencyClient(models.Model):
    """
    Клиенты туристических агентств (отдельно от User Circle)
    """
    
    GENDER_CHOICES = [
        ('M', 'Мужской'),
        ('F', 'Женский'),
        ('O', 'Другой'),
    ]
    
    CLIENT_SEGMENTS = [
        ('vip', 'VIP клиент'),
        ('regular', 'Постоянный клиент'),
        ('new', 'Новый клиент'),
        ('corporate', 'Корпоративный клиент'),
        ('inactive', 'Неактивный клиент'),
    ]
    
    COMMUNICATION_PREFERENCES = [
        ('phone', 'Телефон'),
        ('email', 'Email'),
        ('telegram', 'Telegram'),
        ('whatsapp', 'WhatsApp'),
    ]
    
    # Связь с агентством
    agency = models.ForeignKey(
        'agencies.TravelAgency',
        on_delete=models.CASCADE,
        related_name='clients',
        verbose_name='Агентство'
    )
    
    # Создатель записи
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_clients',
        verbose_name='Создано пользователем'
    )
    
    # Основная информация
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    middle_name = models.CharField(max_length=100, blank=True, verbose_name='Отчество')
    
    # Контактная информация
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Номер телефона должен быть в формате: '+999999999'. До 15 цифр."
    )
    phone = models.CharField(
        validators=[phone_regex],
        max_length=17,
        verbose_name='Телефон'
    )
    email = models.EmailField(blank=True, verbose_name='Email')
    telegram_username = models.CharField(max_length=50, blank=True, verbose_name='Telegram')
    
    # Персональная информация
    birth_date = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, verbose_name='Пол')
    
    # Адрес
    address = models.TextField(blank=True, verbose_name='Адрес')
    city = models.CharField(max_length=100, blank=True, verbose_name='Город')
    country = models.CharField(max_length=100, default='Узбекистан', verbose_name='Страна')
    
    # CRM информация
    segment = models.CharField(
        max_length=20,
        choices=CLIENT_SEGMENTS,
        default='new',
        verbose_name='Сегмент клиента'
    )
    preferred_communication = models.CharField(
        max_length=20,
        choices=COMMUNICATION_PREFERENCES,
        default='phone',
        verbose_name='Предпочитаемый способ связи'
    )
    notes = models.TextField(blank=True, verbose_name='Заметки')
    
    # Статистика
    total_bookings = models.PositiveIntegerField(default=0, verbose_name='Количество бронирований')
    total_spent = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name='Общая сумма покупок')
    
    # Статусы
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    
    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_contact_date = models.DateTimeField(null=True, blank=True, verbose_name='Дата последнего контакта')

    class Meta:
        verbose_name = 'Клиент агентства'
        verbose_name_plural = 'Клиенты агентств'
        constraints = [
            # Уникальность телефона в рамках агентства
            models.UniqueConstraint(
                fields=['agency', 'phone'],
                name='unique_phone_per_agency'
            )
        ]
        indexes = [
            models.Index(fields=['agency', 'phone']),
            models.Index(fields=['agency', 'segment']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.phone})"

    @property
    def full_name(self):
        """Полное имя клиента"""
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return " ".join(filter(None, parts))