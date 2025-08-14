from django.db import models
from apps.users.models import User
from apps.media.models import Media
from apps.agencies.models import TravelAgency
from decimal import Decimal
from django.utils import timezone


class TourCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Tour Category"
        verbose_name_plural = "Tour Categories"

    def __str__(self):
        return self.name


class Destination(models.Model):
    """Направления туров (регионы, города, страны)"""
    name = models.CharField(max_length=100, unique=True, help_text="Название направления")
    description = models.TextField(blank=True, help_text="Описание направления")
    region = models.CharField(
        max_length=50,
        choices=[
            ('uzbekistan', 'Узбекистан'),
            ('central_asia', 'Центральная Азия'),
            ('asia', 'Азия'),
            ('europe', 'Европа'),
            ('other', 'Другое'),
        ],
        default='uzbekistan'
    )
    image = models.ImageField(
        upload_to="destination_images/",
        null=True,
        blank=True,
        help_text="Изображение направления"
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0, help_text="Порядок отображения")

    class Meta:
        verbose_name = "Destination"
        verbose_name_plural = "Destinations"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Tour(models.Model):
    
    TRANSPORT_CHOICES = [
        ('bus', 'Автобус'),
        ('train', 'Поезд'),
        ('car', 'Легковая машина'),
        ('minibus', 'Микроавтобус'),
        ('minivan', 'Маршрутка'),
        ('plane', 'Самолет'),
        ('walking', 'Пешком'),
        ('combined', 'Комбинированный'),
    ]
    title = models.CharField(max_length=200, help_text="Название тура")
    slug = models.SlugField(unique=True)
    agency = models.ForeignKey(
        TravelAgency,
        on_delete=models.CASCADE,
        related_name="tours",
        help_text="Турагентство, которое создало тур"
    )
    description = models.TextField(help_text="Подробное описание маршрута")
    type = models.ForeignKey(
        TourCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tours",
        help_text="Тип/категория тура"
    )

    price_from = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Минимальная цена на карточке"
    )
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Базовая цена без опций"
    )
    distance_from_tashkent_km = models.FloatField(
        null=True,
        blank=True,
        help_text="Расстояние от Ташкента (в км)"
    )
    duration_days = models.PositiveIntegerField(help_text="Количество дней")
    duration_nights = models.PositiveIntegerField(help_text="Количество ночей")
    
    # 🚛 ТРАНСПОРТ - ИНФОРМАЦИЯ О ТУРЕ
    transport = models.CharField(
        max_length=20,
        choices=TRANSPORT_CHOICES,
        default='bus',
        help_text="Основной транспорт для тура"
    )
    
    # УБРАНО: transport_options - заменено на простое поле transport
    # transport_options = models.JSONField(...)
    main_image = models.ForeignKey(
        Media,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tours_as_main_image",
        help_text="Основное изображение тура"
    )
    gallery = models.ManyToManyField(
        Media,
        blank=True,
        related_name="tours",
        help_text="Дополнительные фото тура"
    )
    is_active = models.BooleanField(default=True)
    season_start = models.DateField(
        null=True,
        blank=True,
        help_text="Начало сезона (необязательно)"
    )
    season_end = models.DateField(
        null=True,
        blank=True,
        help_text="Конец сезона (необязательно)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    participants = models.ManyToManyField(
        User,
        blank=True,
        related_name="joined_tours",
        help_text="Пользователи, записавшиеся на тур (на любой дате)"
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Tour"
        verbose_name_plural = "Tours"

    def __str__(self):
        return self.title
    
    @property
    def has_active_sessions(self):
        """Проверяет есть ли у тура активные сессии"""
        return self.sessions.filter(is_active=True).exists()
    
    @property
    def has_upcoming_sessions(self):
        """Проверяет есть ли у тура предстоящие сессии"""
        from datetime import date
        today = date.today()
        return self.sessions.filter(
            is_active=True,
            date_start__gte=today
        ).exists()
    
    @property
    def status_display(self):
        """Возвращает человекочитаемый статус тура"""
        if not self.is_active:
            return "❌ Неактивен"
        elif not self.has_active_sessions:
            return "🔄 Завершен"
        elif self.has_upcoming_sessions:
            return "✅ Активен"
        else:
            return "🚀 В процессе"


class TourSession(models.Model):
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name="sessions",
        help_text="Маршрут, к которому относится эта дата"
    )
    date_start = models.DateField(help_text="Дата начала поездки")
    date_end = models.DateField(
        null=True,
        blank=True,
        help_text="Дата окончания (если многодневный тур)"
    )
    capacity = models.PositiveIntegerField(help_text="Максимальное количество мест")
    available_seats = models.PositiveIntegerField(help_text="Оставшиеся доступные места")
    is_active = models.BooleanField(
        default=True,
        help_text="Отображать эту дату на витрине"
    )
    price_override = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Специальная цена для этой даты (если отличается)"
    )

    class Meta:
        ordering = ["date_start"]
        verbose_name = "Tour Session"
        verbose_name_plural = "Tour Sessions"

    def __str__(self):
        return f"{self.tour.title} on {self.date_start}"
    
    @property
    def is_completed(self):
        """Проверяет завершена ли сессия тура"""
        from datetime import date
        today = date.today()
        
        # Если указана дата окончания - используем ее
        if self.date_end:
            return self.date_end < today
        
        # Если только дата начала - считаем что тур длится 1 день
        return self.date_start < today
    
    @property
    def status_display(self):
        """Возвращает человекочитаемый статус сессии"""
        if not self.is_active:
            return "❌ Неактивна"
        elif self.is_completed:
            return "✅ Завершена"
        else:
            from datetime import date
            today = date.today()
            if self.date_start == today:
                return "🔥 Сегодня"
            elif self.date_start > today:
                return "📅 Предстоящая"
            else:
                return "🚀 В процессе"

    def get_active_promotions(self):
        now = timezone.now()
        return self.promotions.filter(
            is_active=True,
            valid_from__lte=now,
            valid_until__gte=now
        )

    def get_active_promo_codes(self):
        now = timezone.now()
        return self.promo_codes.filter(
            is_active=True,
            valid_from__lte=now,
            valid_until__gte=now
        )

    def calculate_discounted_price(self, base_price, promo_code=None):
        """
        Рассчитывает итоговую цену с учетом акций и промокодов
        """
        now = timezone.now()
        price = Decimal(base_price)

        # Акции
        for promo in self.get_active_promotions():
            if promo.discount_percent:
                price -= (price * promo.discount_percent / Decimal('100'))
            if promo.discount_amount:
                price -= promo.discount_amount

        # Промокод (если указан)
        if promo_code:
            code_qs = self.promo_codes.filter(
                code=promo_code,
                is_active=True,
                valid_from__lte=now,
                valid_until__gte=now,
                usage_limit__gt=models.F('used_count')
            )
            if code_qs.exists():
                code = code_qs.first()
                if code.discount_percent:
                    price -= (price * code.discount_percent / Decimal('100'))
                if code.discount_amount:
                    price -= code.discount_amount

        # Никогда не меньше нуля
        return max(price, Decimal('0'))

    def get_effective_price(self):
        """Возвращает эффективную цену: price_override если есть, иначе base_price тура"""
        if self.price_override:
            return self.price_override
        return self.tour.base_price

class TourProgram(models.Model):
    """Программа тура - общая информация о программе"""
    tour = models.OneToOneField(
        Tour,
        on_delete=models.CASCADE,
        related_name="program",
        help_text="Тур, к которому относится программа"
    )
    overview = models.TextField(
        blank=True,
        help_text="Общий обзор программы тура"
    )
    important_notes = models.TextField(
        blank=True,
        help_text="Важные заметки и рекомендации"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Tour Program"
        verbose_name_plural = "Tour Programs"

    def __str__(self):
        return f"Программа тура: {self.tour.title}"

    @property
    def total_days(self):
        """Общее количество дней в программе"""
        return self.days.count()


class TourProgramDay(models.Model):
    """Программа тура на конкретный день"""
    program = models.ForeignKey(
        TourProgram,
        on_delete=models.CASCADE,
        related_name="days",
        help_text="Программа тура"
    )
    day_number = models.PositiveIntegerField(help_text="Номер дня (1, 2, 3...)")
    title = models.CharField(
        max_length=200,
        help_text="Название дня (например: 'Прибытие в Самарканд')"
    )
    description = models.TextField(
        help_text="Подробное описание программы дня"
    )
    
    # Время
    start_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Время начала программы дня (например: 09:00)"
    )
    end_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Время окончания программы дня (например: 18:00)"
    )
    
    # Места и транспорт
    starting_location = models.CharField(
        max_length=200,
        blank=True,
        help_text="Место начала дня (например: 'Отель Регистан')"
    )
    ending_location = models.CharField(
        max_length=200,
        blank=True,
        help_text="Место окончания дня"
    )
    transport_info = models.CharField(
        max_length=200,
        blank=True,
        help_text="Информация о транспорте на этот день"
    )
    
    # Питание
    meals_included = models.CharField(
        max_length=50,
        choices=[
            ('none', 'Не включено'),
            ('breakfast', 'Завтрак'),
            ('lunch', 'Обед'),
            ('dinner', 'Ужин'),
            ('breakfast_lunch', 'Завтрак + Обед'),
            ('breakfast_dinner', 'Завтрак + Ужин'),
            ('lunch_dinner', 'Обед + Ужин'),
            ('all_meals', 'Завтрак + Обед + Ужин'),
        ],
        default='none',
        help_text="Какое питание включено в этот день"
    )
    
    # Проживание
    accommodation_info = models.CharField(
        max_length=200,
        blank=True,
        help_text="Информация о проживании (название отеля, тип размещения)"
    )
    
    # Медиа
    main_image = models.ForeignKey(
        Media,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tour_program_days_main",
        help_text="Основное изображение дня"
    )
    
    # Дополнительные поля
    distance_km = models.FloatField(
        null=True,
        blank=True,
        help_text="Расстояние в километрах (если день включает переезд)"
    )
    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ('easy', 'Легкий'),
            ('moderate', 'Умеренный'),
            ('hard', 'Сложный'),
        ],
        default='easy',
        help_text="Уровень сложности дня"
    )
    
    # Метаданные
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["program", "day_number"]
        verbose_name = "Tour Program Day"
        verbose_name_plural = "Tour Program Days"
        unique_together = [['program', 'day_number']]

    def __str__(self):
        return f"{self.program.tour.title} - День {self.day_number}: {self.title}"

    @property
    def duration_display(self):
        """Отображение продолжительности дня"""
        if self.start_time and self.end_time:
            return f"{self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')}"
        return "Весь день"

    @property
    def meals_display(self):
        """Человекочитаемое отображение питания"""
        meals_map = {
            'none': 'Не включено',
            'breakfast': 'Завтрак',
            'lunch': 'Обед',
            'dinner': 'Ужин',
            'breakfast_lunch': 'Завтрак + Обед',
            'breakfast_dinner': 'Завтрак + Ужин',
            'lunch_dinner': 'Обед + Ужин',
            'all_meals': 'Завтрак + Обед + Ужин',
        }
        return meals_map.get(self.meals_included, 'Не указано')


class TourProgramActivity(models.Model):
    """Конкретная активность в рамках дня программы тура"""
    day = models.ForeignKey(
        TourProgramDay,
        on_delete=models.CASCADE,
        related_name="activities",
        help_text="День программы"
    )
    order = models.PositiveIntegerField(
        default=1,
        help_text="Порядок активности в течение дня"
    )
    time = models.TimeField(
        null=True,
        blank=True,
        help_text="Время начала активности"
    )
    title = models.CharField(
        max_length=200,
        help_text="Название активности"
    )
    description = models.TextField(
        blank=True,
        help_text="Описание активности"
    )
    location = models.CharField(
        max_length=200,
        blank=True,
        help_text="Место проведения активности"
    )
    duration_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Продолжительность в минутах"
    )
    activity_type = models.CharField(
        max_length=30,
        choices=[
            ('sightseeing', 'Осмотр достопримечательностей'),
            ('museum', 'Посещение музея'),
            ('transport', 'Переезд'),
            ('meal', 'Прием пищи'),
            ('shopping', 'Шоппинг'),
            ('rest', 'Отдых'),
            ('activity', 'Активность/Развлечение'),
            ('accommodation', 'Размещение'),
            ('other', 'Другое'),
        ],
        default='sightseeing',
        help_text="Тип активности"
    )
    
    # Дополнительная информация
    cost_info = models.CharField(
        max_length=200,
        blank=True,
        help_text="Информация о стоимости (включено/не включено/доплата)"
    )
    booking_required = models.BooleanField(
        default=False,
        help_text="Требуется ли предварительная запись"
    )
    notes = models.TextField(
        blank=True,
        help_text="Дополнительные заметки"
    )

    class Meta:
        ordering = ["day", "order", "time"]
        verbose_name = "Tour Program Activity"
        verbose_name_plural = "Tour Program Activities"

    def __str__(self):
        time_str = f" в {self.time.strftime('%H:%M')}" if self.time else ""
        return f"{self.day.program.tour.title} - День {self.day.day_number}: {self.title}{time_str}"

    @property
    def duration_display(self):
        """Отображение продолжительности активности"""
        if self.duration_minutes:
            hours = self.duration_minutes // 60
            minutes = self.duration_minutes % 60
            if hours > 0:
                return f"{hours}ч {minutes}мин" if minutes > 0 else f"{hours}ч"
            return f"{minutes}мин"
        return ""


# Сохраняем старую модель для совместимости
class TourSchedule(models.Model):
    """DEPRECATED: Используйте TourProgram и TourProgramDay вместо этой модели"""
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name="schedule"
    )
    day_number = models.PositiveIntegerField(help_text="Номер дня в программе")
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(
        upload_to="tour_schedule_images/",
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["tour", "day_number"]
        verbose_name = "Tour Schedule (Deprecated)"
        verbose_name_plural = "Tour Schedules (Deprecated)"

    def __str__(self):
        return f"{self.tour.title} - Day {self.day_number}"


class TourParameterDefinition(models.Model):
    tour_type = models.ForeignKey(
        TourCategory,
        on_delete=models.CASCADE,
        related_name="parameters",
        help_text="К какой категории относится параметр"
    )
    name = models.CharField(max_length=100, help_text="Название параметра")
    unit = models.CharField(max_length=50, blank=True, help_text="Единица измерения (например: км, м)")
    data_type = models.CharField(
        max_length=20,
        choices=[
            ("string", "String"),
            ("integer", "Integer"),
            ("float", "Float"),
            ("enum", "Enum")
        ]
    )
    required = models.BooleanField(default=False, help_text="Обязателен ли параметр для заполнения")
    options = models.JSONField(
        blank=True,
        null=True,
        help_text='Список опций для Enum. Пример: ["Easy", "Medium", "Hard"]'
    )

    class Meta:
        verbose_name = "Tour Parameter Definition"
        verbose_name_plural = "Tour Parameter Definitions"

    def __str__(self):
        return f"{self.name} ({self.tour_type.name})"


class TourParameterValue(models.Model):
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name="parameter_values"
    )
    parameter_definition = models.ForeignKey(
        TourParameterDefinition,
        on_delete=models.CASCADE
    )
    value = models.TextField(help_text="Значение параметра (хранится как текст)")

    class Meta:
        verbose_name = "Tour Parameter Value"
        verbose_name_plural = "Tour Parameter Values"

    def __str__(self):
        return f"{self.tour.title} - {self.parameter_definition.name}: {self.value}"


class TourChat(models.Model):
    tour = models.OneToOneField(
        Tour,
        on_delete=models.CASCADE,
        related_name="chat"
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_restricted = models.BooleanField(
        default=True,
        help_text="Если True, писать могут только участники тура"
    )

    class Meta:
        verbose_name = "Tour Chat"
        verbose_name_plural = "Tour Chats"

    def __str__(self):
        return f"Chat for {self.tour.title}"
    



class Promotion(models.Model):
    """
    Акция/скидка для определённой сессии тура
    """
    session = models.ForeignKey(TourSession, on_delete=models.CASCADE, related_name='promotions')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Promotion"
        verbose_name_plural = "Promotions"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.session})"

    def is_currently_valid(self):
        now = timezone.now()
        return self.is_active and self.valid_from <= now <= self.valid_until

    def calculate_discount(self, base_price):
        if not self.is_currently_valid():
            return 0

        discount = 0
        if self.discount_percent:
            discount += (base_price * self.discount_percent / 100)
        if self.discount_amount:
            discount += self.discount_amount
        return min(discount, base_price)

class PromoCode(models.Model):
    """
    Промокод на скидку для определённой сессии тура
    """
    code = models.CharField(max_length=50, unique=True)
    session = models.ForeignKey(TourSession, on_delete=models.CASCADE, related_name='promo_codes')
    description = models.TextField(blank=True)

    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    usage_limit = models.PositiveIntegerField(default=1)
    used_count = models.PositiveIntegerField(default=0)

    min_purchase_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Минимальная сумма покупки для применения промокода"
    )

    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Promo Code"
        verbose_name_plural = "Promo Codes"
        ordering = ['-created_at']

    def __str__(self):
        return self.code

    def is_currently_valid(self):
        now = timezone.now()
        return (
            self.is_active and
            self.used_count < self.usage_limit and
            self.valid_from <= now <= self.valid_until
        )

    def calculate_discount(self, base_price):
        if not self.is_currently_valid():
            return 0

        if self.min_purchase_amount and base_price < self.min_purchase_amount:
            return 0

        discount = 0
        if self.discount_percent:
            discount += (base_price * self.discount_percent / 100)
        if self.discount_amount:
            discount += self.discount_amount
        return min(discount, base_price)


class TourWishlist(models.Model):
    """Запланированные туры пользователя (wishlist)"""
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='wishlisted_tours',
        verbose_name="Пользователь"
    )
    tour = models.ForeignKey(
        'Tour', 
        on_delete=models.CASCADE,
        related_name='wishlist_entries',
        verbose_name="Тур"
    )
    added_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата добавления"
    )
    priority = models.IntegerField(
        choices=[
            (1, 'Высокий'),
            (2, 'Средний'), 
            (3, 'Низкий'),
        ],
        default=2,
        verbose_name="Приоритет"
    )
    notes = models.TextField(
        blank=True,
        verbose_name="Личные заметки",
        help_text="Заметки пользователя о туре"
    )
    
    class Meta:
        unique_together = ('user', 'tour')
        verbose_name = 'Запланированный тур'
        verbose_name_plural = 'Запланированные туры'
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.first_name} → {self.tour.title}"

    @classmethod
    def toggle_wishlist(cls, user, tour):
        """Переключает тур в/из wishlist. Возвращает (объект, создан_ли_новый)"""
        wishlist_item, created = cls.objects.get_or_create(
            user=user,
            tour=tour,
            defaults={'priority': 2}
        )
        
        if not created:
            # Если уже был в wishlist - удаляем
            wishlist_item.delete()
            return None, False
        
        return wishlist_item, True

    @classmethod
    def is_in_wishlist(cls, user, tour):
        """Проверяет находится ли тур в wishlist пользователя"""
        if not user or not user.is_authenticated:
            return False
        return cls.objects.filter(user=user, tour=tour).exists()


class Story(models.Model):
    """Модель для сторисов туров (Instagram-style)"""
    
    tour = models.OneToOneField(
        Tour,
        on_delete=models.CASCADE,
        related_name='story',
        verbose_name='Тур'
    )
    
    video = models.ForeignKey(
        'media.Media',
        on_delete=models.CASCADE,
        related_name='story_videos',
        verbose_name='Видео для сториса',
        help_text='Видео файл для показа в сторисе',
        null=True, 
        blank=True
    )
    
    image = models.ForeignKey(
        'media.Media',
        on_delete=models.CASCADE,
        related_name='story_images',
        verbose_name='Картинка для сториса',
        help_text='Картинка для показа в сторисе (если нет видео)',
        null=True,
        blank=True
    )
    
    title = models.CharField(
        max_length=100,
        verbose_name='Заголовок сториса',
        help_text='Краткий заголовок для показа в сторисе'
    )
    
    description = models.TextField(
        max_length=200,
        verbose_name='Описание сториса',
        help_text='Краткое описание для показа в сторисе'
    )
    
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Порядок отображения',
        help_text='Порядок показа сториса (меньше = раньше)'
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активен',
        help_text='Показывать ли сторис на главной странице'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Сторис тура'
        verbose_name_plural = 'Сторисы туров'
        ordering = ['order', '-created_at']

    def __str__(self):
        return f'Сторис: {self.title} ({self.tour.title})'