from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class TravelAgency(models.Model):
    """
    Туристическое агентство-партнёр
    Используется как в Circle B2C, так и в Agency Management Platform
    """
    
    SUBSCRIPTION_PLANS = [
        ('basic', 'Базовый'),
        ('standard', 'Стандартный'),
        ('premium', 'Премиум'),
        ('enterprise', 'Корпоративный'),
    ]
    
    # Основная информация
    name = models.CharField(max_length=255, unique=True, help_text="Название агентства")
    legal_name = models.CharField(
        max_length=200, 
        blank=True,
        verbose_name='Юридическое название',
        help_text='Полное юридическое название организации'
    )
    description = models.TextField(blank=True, help_text="Описание, информация об агентстве")
    is_active = models.BooleanField(default=True, help_text="Может ли публиковать туры")
    
    # Юридическая информация
    tax_number = models.CharField(
        max_length=20, 
        blank=True,
        verbose_name='ИНН/Налоговый номер',
        help_text='Идентификационный номер налогоплательщика'
    )
    registration_number = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Регистрационный номер',
        help_text='Номер государственной регистрации'
    )
    
    # Контактная информация
    contact_person = models.CharField(max_length=255, blank=True, help_text="Имя контактного лица")
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=50, blank=True)
    website = models.URLField(
        blank=True,
        verbose_name='Веб-сайт',
        help_text='Официальный сайт агентства'
    )
    
    # Адрес
    address = models.TextField(blank=True)
    city = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Город',
        help_text='Город расположения агентства'
    )
    country = models.CharField(
        max_length=100,
        default='Узбекистан',
        verbose_name='Страна'
    )

    logo = models.ImageField(upload_to='agency_logos/', blank=True, null=True)

    # Рейтинг и оценки
    average_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0.00), MaxValueValidator(5.00)],
        help_text="Средняя оценка агентства от пользователей (0.00 - 5.00)"
    )
    total_reviews = models.PositiveIntegerField(
        default=0,
        help_text="Общее количество отзывов"
    )

    # Бизнес информация для Agency Platform
    subscription_plan = models.CharField(
        max_length=20,
        choices=SUBSCRIPTION_PLANS,
        default='basic',
        verbose_name='Тарифный план',
        help_text='Текущий тарифный план агентства'
    )
    is_verified = models.BooleanField(
        default=False,
        verbose_name='Верифицировано',
        help_text='Агентство прошло верификацию Circle'
    )
    
    # Платежные реквизиты
    commission_percent = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=5.00, 
        help_text="Процент комиссии, которую удерживает платформа"
    )

    payme_merchant_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Payme Merchant ID для split-интеграции (на будущее)"
    )
    
    # Настройки интеграции для Agency Platform
    api_key = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='API ключ',
        help_text='Ключ для интеграции с внешними сервисами'
    )
    telegram_bot_token = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Telegram Bot Token',
        help_text='Токен телеграм бота для уведомлений'
    )
    
    # Статистика для Agency Platform
    total_sales = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        verbose_name='Общие продажи',
        help_text='Общая сумма продаж агентства'
    )
    total_tours = models.PositiveIntegerField(
        default=0,
        verbose_name='Количество туров',
        help_text='Общее количество созданных туров'
    )
    total_clients = models.PositiveIntegerField(
        default=0,
        verbose_name='Количество клиентов',
        help_text='Общее количество клиентов агентства'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Travel Agency"
        verbose_name_plural = "Travel Agencies"
        ordering = ['-average_rating', 'name']
        indexes = [
            models.Index(fields=['is_active', 'is_verified']),
            models.Index(fields=['subscription_plan']),
            models.Index(fields=['tax_number']),
        ]

    def __str__(self):
        return self.name

    # Методы для Agency Platform
    def update_statistics(self):
        """Обновление статистики агентства"""
        # Будет реализовано в Agency Platform API
        pass

    @property
    def subscription_plan_display(self):
        """Отображаемое название тарифного плана"""
        return dict(self.SUBSCRIPTION_PLANS).get(self.subscription_plan, self.subscription_plan)

    # Существующий метод
    def update_rating(self):
        """
        Пересчитывает среднюю оценку на основе отзывов
        """
        reviews = self.reviews.filter(is_active=True)
        if reviews.exists():
            self.average_rating = reviews.aggregate(
                avg_rating=models.Avg('rating')
            )['avg_rating'] or 0.00
            self.total_reviews = reviews.count()
        else:
            self.average_rating = 0.00
            self.total_reviews = 0
        self.save(update_fields=['average_rating', 'total_reviews'])


class AgencyReview(models.Model):
    """
    Отзывы пользователей о турагентствах
    """
    agency = models.ForeignKey(
        TravelAgency,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='agency_reviews'
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Оценка от 1 до 5"
    )
    comment = models.TextField(
        blank=True,
        help_text="Текст отзыва"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Показывать ли отзыв"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Agency Review"
        verbose_name_plural = "Agency Reviews"
        unique_together = ('agency', 'user')  # Один отзыв на агентство от пользователя
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} → {self.agency.name} ({self.rating}★)"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Автоматически пересчитываем рейтинг агентства
        self.agency.update_rating()

    def delete(self, *args, **kwargs):
        agency = self.agency
        super().delete(*args, **kwargs)
        # Пересчитываем после удаления
        agency.update_rating()