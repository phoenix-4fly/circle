# Proxy модели для Users в Agency Platform API
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """Proxy модель для User из circle-backend"""
    
    GENDER_CHOICES = [
        ('M', 'Мужчина'),
        ('F', 'Женщина'),
        ('O', 'Предпочитаю не указывать'),
    ]
    
    # Основные поля пользователя
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)
    bio = models.TextField(blank=True)
    interests = models.TextField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    telegram_id = models.BigIntegerField(unique=True, null=True, blank=True)
    last_online = models.DateTimeField(null=True, blank=True)
    
    # Onboarding поля
    onboarding_completed = models.BooleanField(default=False)
    sphere_selected = models.BooleanField(default=False)
    preferences_selected = models.BooleanField(default=False)
    
    # Дополнительные поля, которые могут быть в circle-backend  
    # Эти поля нужны для совместимости с circle-backend админкой
    
    # Связи с другими моделями (через промежуточные таблицы)
    # sphere = ForeignKey к Sphere  
    # specialization = ForeignKey к Specialization
    # preferred_travel_styles = ManyToMany к TravelStyle
    # preferred_travel_locations = ManyToMany к TravelLocation
    # preferred_trip_durations = ManyToMany к TripDuration
    # connections = ManyToMany к себе
    # referral_profile = OneToOne к ReferralPartner

    class Meta:
        managed = True  # Должно быть True для AUTH_USER_MODEL
        db_table = 'users_user'  # Кастомная таблица User из circle-backend

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username


class AgencyUserProfile(models.Model):
    """Proxy модель для AgencyUserProfile из circle-backend"""
    
    USER_ROLES = [
        ('senior_manager', 'Старший менеджер'),
        ('manager', 'Менеджер'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='agency_profile')
    agency = models.ForeignKey('agencies.TravelAgency', on_delete=models.CASCADE, related_name='agency_users')
    role = models.CharField(max_length=20, choices=USER_ROLES, default='manager')
    position = models.CharField(max_length=100, blank=True)
    telegram_chat_id = models.CharField(max_length=50, blank=True)
    notifications_email = models.BooleanField(default=True)
    notifications_telegram = models.BooleanField(default=True)
    working_hours_start = models.TimeField(null=True, blank=True)
    working_hours_end = models.TimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'users_agencyuserprofile'

    def __str__(self):
        return f"{self.user.full_name} ({self.agency.name})"


class AgencyClient(models.Model):
    """Proxy модель для AgencyClient из circle-backend"""
    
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
    
    agency = models.ForeignKey('agencies.TravelAgency', on_delete=models.CASCADE, related_name='clients')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_clients')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=17)
    email = models.EmailField(blank=True)
    telegram_username = models.CharField(max_length=50, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='Узбекистан')
    segment = models.CharField(max_length=20, choices=CLIENT_SEGMENTS, default='new')
    preferred_communication = models.CharField(max_length=20, default='phone')  # Добавлено недостающее поле
    notes = models.TextField(blank=True)
    total_bookings = models.PositiveIntegerField(default=0)
    total_spent = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_contact_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'users_agencyclient'

    def __str__(self):
        return f"{self.full_name} ({self.phone})"

    @property
    def full_name(self):
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return " ".join(filter(None, parts))


# Алиасы для удобства
AgencyUser = AgencyUserProfile
Client = AgencyClient