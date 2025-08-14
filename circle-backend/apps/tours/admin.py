from django.contrib import admin
from .models import (
    TourCategory,
    Tour,
    TourSchedule,
    TourProgram,
    TourProgramDay,
    TourProgramActivity,
    TourParameterDefinition,
    TourParameterValue,
    TourChat,
    TourSession,
    TourWishlist
)
from .models import Promotion, PromoCode
from .models import Story


@admin.register(TourCategory)
class TourCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    search_fields = ("name",)
    list_filter = ("is_active",)
    ordering = ("name",)


class TourParameterValueInline(admin.TabularInline):
    model = TourParameterValue
    extra = 1
    autocomplete_fields = ['parameter_definition']
    fields = ['parameter_definition', 'value']
    verbose_name = "Parameter Value"
    verbose_name_plural = "Parameter Values"


# ===== НОВАЯ СИСТЕМА ПРОГРАММЫ ТУРА =====

class TourProgramActivityInline(admin.TabularInline):
    model = TourProgramActivity
    extra = 1
    fields = [
        'order', 'time', 'title', 'description', 'location',
        'activity_type', 'duration_minutes', 'cost_info'
    ]
    verbose_name = "Активность"
    verbose_name_plural = "Активности"
    ordering = ['order', 'time']

class TourProgramDayInline(admin.StackedInline):
    model = TourProgramDay
    extra = 1
    fields = [
        'day_number', 'title', 'description',
        ('start_time', 'end_time'),
        ('starting_location', 'ending_location'),
        'transport_info', 'meals_included',
        'accommodation_info', 'main_image',
        ('distance_km', 'difficulty_level')
    ]
    verbose_name = "День программы"
    verbose_name_plural = "Дни программы"
    ordering = ['day_number']
    classes = ['days']  # CSS класс для стилизации
    
    def get_extra(self, request, obj=None, **kwargs):
        """
        Определяем количество пустых форм на основе duration_days тура
        """
        if obj and obj.tour:
            existing_days = obj.days.count()
            tour_days = obj.tour.duration_days
            
            if existing_days == 0:
                # Если дней нет - создаем формы для всех дней тура
                return tour_days
            elif existing_days < tour_days:
                # Если дней меньше чем в туре - добавляем недостающие
                return tour_days - existing_days
            else:
                # Если дней достаточно - добавляем только одну пустую форму
                return 1
        return 1
    
    def get_formset(self, request, obj=None, **kwargs):
        """
        Кастомизируем formset для автозаполнения
        """
        formset = super().get_formset(request, obj, **kwargs)
        
        # Добавляем help_text для удобства
        if 'day_number' in formset.form.base_fields:
            formset.form.base_fields['day_number'].help_text = "Автоматически пронумеруется"
        if 'title' in formset.form.base_fields:
            formset.form.base_fields['title'].help_text = "Например: 'Прибытие в Самарканд'"
        if 'description' in formset.form.base_fields:
            formset.form.base_fields['description'].help_text = "Подробное описание программы дня"
            
        return formset

# Специальный inline для интеграции с Tour
class TourProgramInline(admin.StackedInline):
    model = TourProgram
    extra = 0
    max_num = 1  # Только одна программа на тур
    fields = [
        'overview', 'important_notes'
    ]
    verbose_name = "Программа тура"
    verbose_name_plural = "Программа тура"
    
    def get_extra(self, request, obj=None, **kwargs):
        # Если тур новый или без программы - показываем форму для создания
        if not obj or not hasattr(obj, 'program'):
            return 1
        return 0

# ===== СТАРАЯ СИСТЕМА (DEPRECATED) =====

class TourScheduleInline(admin.StackedInline):
    model = TourSchedule
    extra = 0  # Уменьшаем, так как это deprecated
    fields = ['day_number', 'title', 'description', 'image']
    verbose_name = "Program Day (Deprecated)"
    verbose_name_plural = "Program Schedule (Deprecated)"


class TourSessionInline(admin.TabularInline):
    model = TourSession
    extra = 1
    fields = [
        'date_start', 'date_end', 'capacity',
        'available_seats', 'price_override', 'is_active'
    ]
    readonly_fields = ['available_seats']
    verbose_name = "Tour Date"
    verbose_name_plural = "Available Dates"
    ordering = ['date_start']


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ("title", "agency", "type", "transport", "price_from", "sessions_count", "has_program", "is_active")
    list_filter = ("is_active", "type", "agency", "created_at", "season_start")
    search_fields = ("title", "description", "agency__name")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ['agency', 'type', 'participants']
    inlines = [TourSessionInline, TourParameterValueInline, TourProgramInline, TourScheduleInline]
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'agency', 'type', 'description')
        }),
        ('Pricing & Details', {
            'fields': (
                'price_from', 'base_price', 'duration_days', 'duration_nights',
                'transport', 'distance_from_tashkent_km', 'season_start', 'season_end'
            )
        }),
        ('Images', {
            'fields': ('main_image', 'gallery')
        }),
        ('Meta', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )
    
    actions = ['activate_tours', 'deactivate_tours', 'create_programs']
    
    def sessions_count(self, obj):
        return obj.sessions.count()
    sessions_count.short_description = 'Sessions'
    
    def has_program(self, obj):
        return hasattr(obj, 'program') and obj.program is not None
    has_program.boolean = True
    has_program.short_description = 'Программа'
    
    def activate_tours(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} tours activated.')
    activate_tours.short_description = "Activate selected tours"
    
    def deactivate_tours(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} tours deactivated.')
    deactivate_tours.short_description = "Deactivate selected tours"
    
    def create_programs(self, request, queryset):
        """
        Создаем программы для выбранных туров
        """
        created_count = 0
        for tour in queryset:
            if not hasattr(tour, 'program') or tour.program is None:
                # Создаем программу
                from .models import TourProgram, TourProgramDay
                program = TourProgram.objects.create(
                    tour=tour,
                    overview=f"Программа {tour.duration_days}-дневного тура",
                    important_notes="Уточняйте детали у менеджера"
                )
                
                # Создаем базовые дни
                for day_num in range(1, tour.duration_days + 1):
                    TourProgramDay.objects.create(
                        program=program,
                        day_number=day_num,
                        title=f"День {day_num}",
                        description=f"Программа {day_num}-го дня тура",
                        difficulty_level='easy'
                    )
                created_count += 1
        
        self.message_user(request, f'Создано программ: {created_count}')
    create_programs.short_description = "Создать программы для туров"
    
    def save_model(self, request, obj, form, change):
        """
        При сохранении тура автоматически создаем умную программу на основе категории
        """
        super().save_model(request, obj, form, change)
        
        # Если это новый тур или у тура нет программы - создаем её
        if not hasattr(obj, 'program') or obj.program is None:
            from .tour_templates import create_program_from_template
            try:
                program = create_program_from_template(obj)
                self.message_user(
                    request, 
                    f'✅ Создана умная программа тура на основе категории "{obj.type.name if obj.type else "Базовая"}"',
                    level='SUCCESS'
                )
            except Exception as e:
                # Fallback к базовой программе при ошибке
                from .models import TourProgram, TourProgramDay
                program = TourProgram.objects.create(
                    tour=obj,
                    overview=f"Программа {obj.duration_days}-дневного тура '{obj.title}'",
                    important_notes="Рекомендуется заполнить детальную программу по дням"
                )
                
                # Создаем базовые дни программы
                for day_num in range(1, obj.duration_days + 1):
                    TourProgramDay.objects.create(
                        program=program,
                        day_number=day_num,
                        title=f"День {day_num}",
                        description=f"Программа {day_num}-го дня тура",
                        difficulty_level='easy'
                    )
                
                self.message_user(
                    request, 
                    f'⚠️ Создана базовая программа (ошибка шаблона: {str(e)})',
                    level='WARNING'
                )


@admin.register(TourSession)
class TourSessionAdmin(admin.ModelAdmin):
    list_display = (
        "tour", "date_start", "date_end",
        "capacity", "available_seats", "price_override", "is_active"
    )
    list_filter = ("is_active", "tour")
    search_fields = ("tour__title",)
    autocomplete_fields = ['tour']
    ordering = ['date_start']


@admin.register(TourSchedule)
class TourScheduleAdmin(admin.ModelAdmin):
    list_display = ("tour", "day_number", "title")
    list_filter = ("tour",)
    search_fields = ("tour__title", "title")
    ordering = ("tour", "day_number")
    autocomplete_fields = ['tour']


@admin.register(TourParameterDefinition)
class TourParameterDefinitionAdmin(admin.ModelAdmin):
    list_display = ("name", "tour_type", "data_type", "required")
    list_filter = ("tour_type", "data_type", "required")
    search_fields = ("name",)
    ordering = ("tour_type", "name")
    autocomplete_fields = ['tour_type']


@admin.register(TourParameterValue)
class TourParameterValueAdmin(admin.ModelAdmin):
    list_display = ("tour", "parameter_definition", "value")
    list_filter = ("parameter_definition__tour_type",)
    search_fields = ("tour__title", "parameter_definition__name", "value")
    autocomplete_fields = ['tour', 'parameter_definition']


@admin.register(TourChat)
class TourChatAdmin(admin.ModelAdmin):
    list_display = ("tour", "name", "is_restricted")
    search_fields = ("tour__title", "name")
    autocomplete_fields = ['tour']







@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ('name', 'session', 'discount_percent', 'discount_amount', 'valid_from', 'valid_until', 'is_active')
    list_filter = ('is_active', 'valid_from', 'valid_until', 'session__tour__agency')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'session', 'is_active')
        }),
        ('Discount', {
            'fields': ('discount_percent', 'discount_amount')
        }),
        ('Validity', {
            'fields': ('valid_from', 'valid_until')
        }),
        ('Meta', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'session', 'discount_percent', 'discount_amount', 'usage_limit', 'used_count', 'valid_from', 'valid_until', 'is_active')
    list_filter = ('is_active', 'valid_from', 'valid_until', 'session__tour__agency')
    search_fields = ('code', 'description')
    readonly_fields = ('created_at', 'updated_at', 'used_count')

    fieldsets = (
        (None, {
            'fields': ('code', 'description', 'session', 'is_active')
        }),
        ('Discount', {
            'fields': ('discount_percent', 'discount_amount')
        }),
        ('Usage', {
            'fields': ('usage_limit', 'used_count')
        }),
        ('Validity', {
            'fields': ('valid_from', 'valid_until')
        }),
        ('Meta', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(TourWishlist)
class TourWishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'tour', 'priority', 'added_at')
    list_filter = ('priority', 'added_at', 'tour__agency', 'tour__type')
    search_fields = ('user__first_name', 'user__last_name', 'user__username', 'tour__title')
    autocomplete_fields = ['user', 'tour']
    readonly_fields = ('added_at',)
    
    fieldsets = (
        (None, {
            'fields': ('user', 'tour', 'priority')
        }),
        ('Details', {
            'fields': ('notes', 'added_at')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'tour', 'tour__agency')
    
    actions = ['set_high_priority', 'set_medium_priority', 'set_low_priority']
    
    def set_high_priority(self, request, queryset):
        updated = queryset.update(priority=1)
        self.message_user(request, f'{updated} записей помечены как высокий приоритет.')
    set_high_priority.short_description = "Установить высокий приоритет"
    
    def set_medium_priority(self, request, queryset):
        updated = queryset.update(priority=2)
        self.message_user(request, f'{updated} записей помечены как средний приоритет.')
    set_medium_priority.short_description = "Установить средний приоритет"
    
    def set_low_priority(self, request, queryset):
        updated = queryset.update(priority=3)
        self.message_user(request, f'{updated} записей помечены как низкий приоритет.')
    set_low_priority.short_description = "Установить низкий приоритет"


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'tour', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'tour__title']
    list_editable = ['order', 'is_active']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('tour', 'title', 'description')
        }),
        ('Медиа', {
            'fields': ('video', 'image')
        }),
        ('Настройки отображения', {
            'fields': ('order', 'is_active')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# ===== АДМИНЫ ДЛЯ НОВОЙ СИСТЕМЫ ПРОГРАММЫ ТУРА =====

@admin.register(TourProgram)
class TourProgramAdmin(admin.ModelAdmin):
    list_display = ['tour', 'total_days', 'created_at', 'updated_at']
    list_filter = ['created_at', 'tour__agency', 'tour__type']
    search_fields = ['tour__title', 'overview']
    autocomplete_fields = ['tour']
    readonly_fields = ['created_at', 'updated_at', 'total_days']
    inlines = [TourProgramDayInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('tour', 'overview', 'important_notes')
        }),
        ('Статистика', {
            'fields': ('total_days',),
            'classes': ('collapse',)
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def total_days(self, obj):
        return obj.total_days
    total_days.short_description = 'Количество дней'
    
    def get_formsets_with_inlines(self, request, obj=None):
        """
        Автоматически создаем дни программы на основе duration_days тура
        """
        for inline in self.get_inline_instances(request, obj):
            if isinstance(inline, TourProgramDayInline) and obj and obj.tour:
                # Устанавливаем количество дней на основе тура
                tour_days = obj.tour.duration_days
                existing_days = obj.days.count() if obj else 0
                
                if existing_days < tour_days:
                    inline.extra = tour_days - existing_days
                else:
                    inline.extra = 1  # Всегда есть возможность добавить еще день
            
            yield inline.get_formset(request, obj), inline
    
    def save_model(self, request, obj, form, change):
        """
        При сохранении программы тура автоматически создаем дни если их нет
        """
        super().save_model(request, obj, form, change)
        
        # Создаем базовые дни программы если их нет
        if obj.tour and obj.days.count() == 0:
            for day_num in range(1, obj.tour.duration_days + 1):
                TourProgramDay.objects.create(
                    program=obj,
                    day_number=day_num,
                    title=f"День {day_num}",
                    description=f"Программа {day_num}-го дня тура",
                    difficulty_level='easy'
                )


@admin.register(TourProgramDay)
class TourProgramDayAdmin(admin.ModelAdmin):
    list_display = [
        'program_tour_title', 'day_number', 'title', 
        'duration_display', 'meals_display', 'difficulty_level'
    ]
    list_filter = [
        'difficulty_level', 'meals_included', 
        'program__tour__agency', 'program__tour__type'
    ]
    search_fields = [
        'program__tour__title', 'title', 'description',
        'starting_location', 'ending_location'
    ]
    autocomplete_fields = ['program', 'main_image']
    readonly_fields = ['created_at', 'updated_at', 'duration_display', 'meals_display']
    inlines = [TourProgramActivityInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('program', 'day_number', 'title', 'description')
        }),
        ('Время', {
            'fields': (('start_time', 'end_time'), 'duration_display')
        }),
        ('Места и транспорт', {
            'fields': (
                ('starting_location', 'ending_location'),
                'transport_info', 'distance_km'
            )
        }),
        ('Питание и проживание', {
            'fields': ('meals_included', 'meals_display', 'accommodation_info')
        }),
        ('Медиа и дополнительно', {
            'fields': ('main_image', 'difficulty_level')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def program_tour_title(self, obj):
        return obj.program.tour.title
    program_tour_title.short_description = 'Тур'
    program_tour_title.admin_order_field = 'program__tour__title'


@admin.register(TourProgramActivity)
class TourProgramActivityAdmin(admin.ModelAdmin):
    list_display = [
        'day_program_tour', 'day_number', 'order', 'time',
        'title', 'activity_type', 'duration_display', 'location'
    ]
    list_filter = [
        'activity_type', 'booking_required',
        'day__program__tour__agency', 'day__program__tour__type'
    ]
    search_fields = [
        'day__program__tour__title', 'title', 'description',
        'location', 'cost_info'
    ]
    autocomplete_fields = ['day']
    readonly_fields = ['duration_display']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('day', 'order', 'time', 'title', 'description')
        }),
        ('Детали', {
            'fields': (
                'activity_type', 'location', 'duration_minutes', 
                'duration_display'
            )
        }),
        ('Дополнительная информация', {
            'fields': ('cost_info', 'booking_required', 'notes')
        }),
    )
    
    def day_program_tour(self, obj):
        return f"{obj.day.program.tour.title}"
    day_program_tour.short_description = 'Тур'
    day_program_tour.admin_order_field = 'day__program__tour__title'
    
    def day_number(self, obj):
        return obj.day.day_number
    day_number.short_description = 'День'
    day_number.admin_order_field = 'day__day_number'