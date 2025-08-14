# Proxy модели для Tours в Agency Platform API
from django.db import models
from decimal import Decimal


class Tour(models.Model):
    """Proxy модель для Tour из circle-backend"""
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=50)
    description = models.TextField(blank=True)
    price_from = models.DecimalField(max_digits=10, decimal_places=2)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    distance_from_tashkent_km = models.FloatField()
    duration_days = models.PositiveIntegerField()
    duration_nights = models.PositiveIntegerField()
    # 🚛 ТРАНСПОРТ - ИНФОРМАЦИЯ О ТУРЕ (НОВОЕ ПОЛЕ)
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
    transport = models.CharField(
        max_length=20,
        choices=TRANSPORT_CHOICES,
        default='bus',
        help_text="Основной транспорт для тура"
    )
    # УБРАНО: transport_options - заменено на простое поле transport
    is_active = models.BooleanField(default=True)
    season_start = models.DateField(null=True, blank=True)
    season_end = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    agency = models.ForeignKey('agencies.TravelAgency', on_delete=models.CASCADE, related_name='tours')
    type = models.ForeignKey('TourCategory', on_delete=models.CASCADE, related_name='tours')  # ИСПРАВЛЕНО: type_id в БД
    main_image = models.ForeignKey('media.Media', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Главное изображение", help_text="Основное изображение тура для карточки")

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'tours_tour'

    def __str__(self):
        return self.title


class TourCategory(models.Model):
    """Proxy модель для TourCategory из circle-backend"""
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'tours_tourcategory'

    def __str__(self):
        return self.name


class TourSession(models.Model):
    """Proxy модель для TourSession из circle-backend"""
    
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='sessions')
    date_start = models.DateField()
    date_end = models.DateField()
    capacity = models.PositiveIntegerField()  # ИСПРАВЛЕНО: capacity в БД
    available_seats = models.PositiveIntegerField()  # ИСПРАВЛЕНО: available_seats в БД
    is_active = models.BooleanField(default=True)
    price_override = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # ИСПРАВЛЕНО: price_override в БД

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'tours_toursession'

    def __str__(self):
        return f"{self.tour.title} - {self.date_start}"


class TourGallery(models.Model):
    """
    Связь между турами и медиафайлами (галерея)
    Использует существующую таблицу из circle-backend
    """
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE)
    media = models.ForeignKey('media.Media', on_delete=models.CASCADE)

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'tours_tour_gallery'  # Используем существующую M2M таблицу
        unique_together = ('tour', 'media')


class TourStory(models.Model):
    """
    Сторисы туров (видео/изображения для Stories)
    Использует существующую таблицу из circle-backend
    """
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
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'tours_story'  # Используем существующую таблицу
        verbose_name = 'Сторис тура'
        verbose_name_plural = 'Сторисы туров'
        ordering = ['order', '-created_at']

    def __str__(self):
        return f'Сторис: {self.title} ({self.tour.title})'


# ===== МОДЕЛИ ПРОГРАММЫ ТУРА =====

class TourProgram(models.Model):
    """Proxy модель для TourProgram из circle-backend"""
    
    tour = models.OneToOneField(
        Tour,
        on_delete=models.CASCADE,
        related_name="program",
        verbose_name="Тур"
    )
    overview = models.TextField(
        blank=True,
        verbose_name="Обзор программы",
        help_text="Общий обзор программы тура"
    )
    important_notes = models.TextField(
        blank=True,
        verbose_name="Важные заметки",
        help_text="Важные заметки и рекомендации"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = True
        db_table = 'tours_tourprogram'
        verbose_name = "Программа тура"
        verbose_name_plural = "Программы туров"

    def __str__(self):
        return f"Программа тура: {self.tour.title}"

    @property
    def total_days(self):
        """Общее количество дней в программе"""
        return self.days.count()


class TourProgramDay(models.Model):
    """Proxy модель для TourProgramDay из circle-backend"""
    
    MEALS_CHOICES = [
        ('none', 'Не включено'),
        ('breakfast', 'Завтрак'),
        ('lunch', 'Обед'),
        ('dinner', 'Ужин'),
        ('breakfast_lunch', 'Завтрак + Обед'),
        ('breakfast_dinner', 'Завтрак + Ужин'),
        ('lunch_dinner', 'Обед + Ужин'),
        ('all_meals', 'Завтрак + Обед + Ужин'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Легкий'),
        ('moderate', 'Умеренный'),
        ('hard', 'Сложный'),
    ]
    
    program = models.ForeignKey(
        TourProgram,
        on_delete=models.CASCADE,
        related_name="days",
        verbose_name="Программа тура"
    )
    day_number = models.PositiveIntegerField(verbose_name="Номер дня")
    title = models.CharField(
        max_length=200,
        verbose_name="Название дня",
        help_text="Например: 'Прибытие в Самарканд'"
    )
    description = models.TextField(verbose_name="Описание программы дня")
    start_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Время начала"
    )
    end_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Время окончания"
    )
    starting_location = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Место начала"
    )
    ending_location = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Место окончания"
    )
    transport_info = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Информация о транспорте"
    )
    meals_included = models.CharField(
        max_length=50,
        choices=MEALS_CHOICES,
        default='none',
        verbose_name="Включенное питание"
    )
    accommodation_info = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Информация о проживании"
    )
    main_image = models.ForeignKey(
        'media.Media',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tour_program_days_main",
        verbose_name="Основное изображение дня"
    )
    distance_km = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Расстояние в километрах"
    )
    difficulty_level = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='easy',
        verbose_name="Уровень сложности"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = True
        db_table = 'tours_tourprogramday'
        ordering = ["program", "day_number"]
        verbose_name = "День программы тура"
        verbose_name_plural = "Дни программы тура"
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
        return dict(self.MEALS_CHOICES).get(self.meals_included, 'Не указано')


class TourProgramActivity(models.Model):
    """Proxy модель для TourProgramActivity из circle-backend"""
    
    ACTIVITY_TYPE_CHOICES = [
        ('sightseeing', 'Осмотр достопримечательностей'),
        ('museum', 'Посещение музея'),
        ('transport', 'Переезд'),
        ('meal', 'Прием пищи'),
        ('shopping', 'Шоппинг'),
        ('rest', 'Отдых'),
        ('activity', 'Активность/Развлечение'),
        ('accommodation', 'Размещение'),
        ('other', 'Другое'),
    ]
    
    day = models.ForeignKey(
        TourProgramDay,
        on_delete=models.CASCADE,
        related_name="activities",
        verbose_name="День программы"
    )
    order = models.PositiveIntegerField(
        default=1,
        verbose_name="Порядок активности"
    )
    time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Время начала"
    )
    title = models.CharField(
        max_length=200,
        verbose_name="Название активности"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание активности"
    )
    location = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Место проведения"
    )
    duration_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Продолжительность в минутах"
    )
    activity_type = models.CharField(
        max_length=30,
        choices=ACTIVITY_TYPE_CHOICES,
        default='sightseeing',
        verbose_name="Тип активности"
    )
    cost_info = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Информация о стоимости"
    )
    booking_required = models.BooleanField(
        default=False,
        verbose_name="Требуется предварительная запись"
    )
    notes = models.TextField(
        blank=True,
        verbose_name="Дополнительные заметки"
    )

    class Meta:
        managed = True
        db_table = 'tours_tourprogramactivity'
        ordering = ["day", "order", "time"]
        verbose_name = "Активность программы тура"
        verbose_name_plural = "Активности программы тура"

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