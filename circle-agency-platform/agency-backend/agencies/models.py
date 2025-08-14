# Proxy модели для Agency Platform API
# Мы работаем с общей БД, но используем прямые SQL запросы через Django ORM

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class TravelAgency(models.Model):
    """
    Proxy модель для TravelAgency из circle-backend
    """
    
    SUBSCRIPTION_PLANS = [
        ('basic', 'Базовый'),
        ('standard', 'Стандартный'),
        ('premium', 'Премиум'),
        ('enterprise', 'Корпоративный'),
    ]
    
    name = models.CharField(max_length=255, unique=True)
    legal_name = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    tax_number = models.CharField(max_length=20, blank=True)
    registration_number = models.CharField(max_length=50, blank=True)
    contact_person = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=50, blank=True)
    website = models.URLField(blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='Узбекистан')
    logo = models.ImageField(upload_to='agency_logos/', blank=True, null=True)
    
    # Рейтинги
    average_rating = models.DecimalField(
        max_digits=3, decimal_places=2, default=0.00,
        validators=[MinValueValidator(0.00), MaxValueValidator(5.00)]
    )
    total_reviews = models.PositiveIntegerField(default=0)
    
    # Бизнес информация
    subscription_plan = models.CharField(
        max_length=20, choices=SUBSCRIPTION_PLANS, default='basic'
    )
    is_verified = models.BooleanField(default=False)
    commission_percent = models.DecimalField(max_digits=5, decimal_places=2, default=5.00)
    payme_merchant_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Интеграции
    api_key = models.CharField(max_length=100, blank=True)
    telegram_bot_token = models.CharField(max_length=200, blank=True)
    
    # Статистика
    total_sales = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_tours = models.PositiveIntegerField(default=0)
    total_clients = models.PositiveIntegerField(default=0)
    
    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'agencies_travelagency'  # Используем существующую таблицу
        verbose_name = "Travel Agency"
        verbose_name_plural = "Travel Agencies"

    def __str__(self):
        return self.name


# Алиас для удобства
Agency = TravelAgency