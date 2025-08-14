# Упрощенная админка для tours  
from django.contrib import admin
from django.utils.html import format_html
from .models import Tour, TourCategory, TourSession, TourGallery, TourStory, TourProgram, TourProgramDay, TourProgramActivity
from .forms import SimpleTourForm, SimpleTourSessionForm, TourMediaForm


# ===== INLINES ДЛЯ ПРОГРАММЫ ТУРА =====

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
    classes = ['days']
    
    def get_extra(self, request, obj=None, **kwargs):
        """Определяем количество пустых форм на основе duration_days тура"""
        if obj and obj.tour:
            existing_days = obj.days.count()
            tour_days = obj.tour.duration_days
            
            if existing_days == 0:
                return tour_days
            elif existing_days < tour_days:
                return tour_days - existing_days
            else:
                return 1
        return 1

# Это будет простое решение - покажем информацию в TourProgramInline
    
    def get_formset(self, request, obj=None, **kwargs):
        """Умные поля в зависимости от категории"""
        formset = super().get_formset(request, obj, **kwargs)
        
        if obj and obj.type:
            category_name = obj.type.name
            form_fields = formset.form.base_fields
            
            # Настраиваем заголовок и подсказки
            if 'Культурный' in category_name:
                self.verbose_name = "🏛️ День культурной программы"
                if 'description' in form_fields:
                    form_fields['description'].help_text = "🏛️ Достопримечательности, экскурсии, музеи, культурные мероприятия"
                if 'starting_location' in form_fields:
                    form_fields['starting_location'].help_text = "📍 Место встречи/начала экскурсий"
                    
            elif 'Горный' in category_name:
                self.verbose_name = "⛰️ День горной программы"
                if 'description' in form_fields:
                    form_fields['description'].help_text = "⛰️ Маршрут, высота, километраж, сложность, что увидите"
                if 'difficulty_level' in form_fields:
                    form_fields['difficulty_level'].help_text = "🏔️ Физическая сложность дня (1-легко, 5-очень сложно)"
                if 'starting_location' in form_fields:
                    form_fields['starting_location'].help_text = "🏕️ Точка старта (укажите высоту)"
                    
            elif 'Приключенческий' in category_name:
                self.verbose_name = "🚀 День приключений"
                if 'description' in form_fields:
                    form_fields['description'].help_text = "🚀 Экстремальные активности, приключения, адреналин"
                if 'difficulty_level' in form_fields:
                    form_fields['difficulty_level'].help_text = "💪 Уровень экстрима и физнагрузки"
                    
        return formset
    
    def get_extra(self, request, obj=None, **kwargs):
        """Автоматически создаем нужное количество дней"""
        if obj and obj.pk and obj.duration_days:
            # Если тур уже сохранен и у него есть программа
            if hasattr(obj, 'program') and obj.program:
                existing_days = obj.program.days.count()
                needed_days = obj.duration_days
                
                if existing_days < needed_days:
                    return needed_days - existing_days
                elif existing_days == 0:
                    return needed_days
                else:
                    return 0  # Показываем существующие дни
            else:
                return obj.duration_days  # Создаем все дни сразу
        return 1  # По умолчанию один день


class TourProgramInline(admin.StackedInline):
    model = TourProgram
    extra = 0
    max_num = 1
    can_delete = False
    
    fields = ['overview', 'important_notes']
    
    verbose_name = "📋 ПРОГРАММА ТУРА - ВСЕ В ОДНОМ МЕСТЕ"
    verbose_name_plural = "📋 ПРОГРАММА ТУРА"
    
    def get_formset(self, request, obj=None, **kwargs):
        """Кастомизируем formset с учетом категории тура"""
        formset = super().get_formset(request, obj, **kwargs)
        
        # Настраиваем help_text в зависимости от категории
        if obj and obj.type:
            category_name = obj.type.name
            if 'overview' in formset.form.base_fields:
                if 'Культурный' in category_name:
                    formset.form.base_fields['overview'].help_text = "🏛️ Общее описание культурных объектов и исторической значимости тура"
                elif 'Горный' in category_name:
                    formset.form.base_fields['overview'].help_text = "⛰️ Общее описание маршрута, высот, сложности и горных красот"
                elif 'Приключенческий' in category_name:
                    formset.form.base_fields['overview'].help_text = "🚀 Общее описание активностей, приключений и адреналина"
                else:
                    formset.form.base_fields['overview'].help_text = "📝 Общий обзор программы тура"
                    
            if 'important_notes' in formset.form.base_fields:
                if 'Культурный' in category_name:
                    formset.form.base_fields['important_notes'].help_text = "ℹ️ Дресс-код, правила посещения, рекомендации"
                elif 'Горный' in category_name:
                    formset.form.base_fields['important_notes'].help_text = "⚠️ Требования к физподготовке, снаряжение, погодные условия"
                elif 'Приключенческий' in category_name:
                    formset.form.base_fields['important_notes'].help_text = "⚡ Требования безопасности, ограничения, что взять с собой"
                else:
                    formset.form.base_fields['important_notes'].help_text = "📋 Важные заметки и рекомендации"
        
        return formset
    
    def get_extra(self, request, obj=None, **kwargs):
        """Показываем форму только для туров без программы"""
        if not obj:
            return 1
        if not hasattr(obj, 'program') or obj.program is None:
            return 1
        return 0
    
    def program_status(self, obj):
        """Показывает статус программы и ссылки на редактирование дней"""
        if not obj or not obj.pk:
            return format_html('<div style="color: #666;">Программа будет доступна после сохранения</div>')
        
        days_count = obj.days.count()
        activities_count = sum(day.activities.count() for day in obj.days.all())
        
        # Создаем ссылки на дни
        days_links = []
        for day in obj.days.all().order_by('day_number'):
            day_url = f'/admin/tours/tourprogramday/{day.id}/change/'
            days_links.append(f'<a href="{day_url}" target="_blank">День {day.day_number}: {day.title}</a>')
        
        days_html = '<br/>'.join(days_links) if days_links else 'Дни программы не созданы'
        
        # Кнопка для добавления нового дня
        add_day_url = f'/admin/tours/tourprogramday/add/?program={obj.id}'
        
        return format_html(
            '<div style="background: #f8f9fa; padding: 10px; border-radius: 5px;">'
            '<strong>📊 Статистика:</strong> {} дней, {} активностей<br/><br/>'
            '<strong>📅 Дни программы:</strong><br/>{}<br/><br/>'
            '<a href="{}" target="_blank" class="button" style="background: #417690; color: white; padding: 5px 10px; text-decoration: none; border-radius: 3px;">'
            '➕ Добавить день</a>'
            '</div>',
            days_count,
            activities_count,
            days_html,
            add_day_url
        )
    program_status.short_description = "📋 Управление программой"
    
    def days_management(self, obj):
        """Показывает все дни программы для управления прямо здесь"""
        if not obj or not obj.pk:
            return format_html('<div style="color: #666;">Сохраните тур, затем заполните программу по дням</div>')
        
        tour = obj.tour
        days = obj.days.all().order_by('day_number')
        
        # Определяем сколько дней нужно
        needed_days = tour.duration_days if tour.duration_days else 1
        existing_days = len(days)
        
        html_parts = []
        
        # Показываем статистику
        activities_count = sum(day.activities.count() for day in days)
        html_parts.append(f'''
            <div style="background: #e7f3ff; padding: 10px; margin-bottom: 15px; border-radius: 5px;">
                <strong>📊 Статистика:</strong> {existing_days} из {needed_days} дней заполнено, {activities_count} активностей
            </div>
        ''')
        
        # Показываем существующие дни
        for day in days:
            activities = day.activities.all()
            html_parts.append(f'''
                <div style="border: 1px solid #ddd; padding: 15px; margin-bottom: 10px; border-radius: 5px;">
                    <h4>📅 День {day.day_number}: {day.title or "Без названия"}</h4>
                    <p><strong>Время:</strong> {day.start_time or "—"} - {day.end_time or "—"}</p>
                    <p><strong>Описание:</strong> {day.description[:100] + "..." if day.description and len(day.description) > 100 else day.description or "Не заполнено"}</p>
                    <p><strong>Маршрут:</strong> {day.starting_location or "—"} → {day.ending_location or "—"}</p>
                    <p><strong>Активности:</strong> {activities.count()} шт.</p>
                    <div style="margin-top: 10px;">
                        <a href="/admin/tours/tourprogramday/{day.id}/change/" target="_blank" 
                           style="background: #417690; color: white; padding: 5px 10px; text-decoration: none; border-radius: 3px; margin-right: 10px;">
                            ✏️ Редактировать день</a>
                        <a href="/admin/tours/tourprogramactivity/add/?day={day.id}" target="_blank"
                           style="background: #28a745; color: white; padding: 5px 10px; text-decoration: none; border-radius: 3px;">
                            ➕ Добавить активность</a>
                    </div>
                </div>
            ''')
        
        # Показываем недостающие дни с кнопками создания
        for day_num in range(existing_days + 1, needed_days + 1):
            html_parts.append(f'''
                <div style="border: 2px dashed #ccc; padding: 15px; margin-bottom: 10px; border-radius: 5px; background: #f9f9f9;">
                    <h4>📅 День {day_num}: <span style="color: #999;">Не заполнен</span></h4>
                    <p style="color: #666;">Этот день еще не создан. Нажмите кнопку ниже для создания.</p>
                    <div style="margin-top: 10px;">
                        <a href="/admin/tours/tourprogramday/add/?program={obj.id}&day_number={day_num}" target="_blank"
                           style="background: #28a745; color: white; padding: 8px 15px; text-decoration: none; border-radius: 3px; margin-right: 10px;">
                            ➕ Создать день {day_num}</a>
                        <small style="color: #666;">Откроется в новой вкладке</small>
                    </div>
                </div>
            ''')
        
        return format_html(''.join(html_parts))
    
    days_management.short_description = "📅 Управление днями программы"


class SimpleDayInline(admin.StackedInline):
    """📅 ПРОСТЫЕ ДНИ ПРОГРАММЫ - ПРЯМО В ТУРЕ"""
    model = TourProgramDay
    extra = 0
    can_delete = True
    
    fields = [
        'day_number', 'title', 'description',
        ('start_time', 'end_time'),
        ('starting_location', 'ending_location'),
        ('meals_included', 'difficulty_level')
    ]
    
    verbose_name = "📅 День программы"
    verbose_name_plural = "📅 ДНИ ПРОГРАММЫ ТУРА"
    
    def get_queryset(self, request):
        """Показываем дни только для программы этого тура"""
        qs = super().get_queryset(request)
        # Получаем tour_id из URL или request
        if hasattr(self, '_current_tour_id'):
            return qs.filter(program__tour_id=self._current_tour_id)
        return qs.none()
    
    def get_formset(self, request, obj=None, **kwargs):
        """Настраиваем поля по категории тура"""
        if obj:
            self._current_tour_id = obj.id
            # Создаем программу если её нет
            if not hasattr(obj, 'program') or not obj.program:
                from tours.models import TourProgram
                program, created = TourProgram.objects.get_or_create(
                    tour=obj,
                    defaults={
                        'overview': f'Программа тура "{obj.title}"',
                        'important_notes': 'Детали уточняются'
                    }
                )
        
        formset = super().get_formset(request, obj, **kwargs)
        
        # Настраиваем поля по категории
        if obj and obj.type:
            category_name = obj.type.name
            form_fields = formset.form.base_fields
            
            if 'Культурный' in category_name:
                if 'description' in form_fields:
                    form_fields['description'].help_text = "🏛️ Достопримечательности, экскурсии, музеи"
            elif 'Горный' in category_name:
                if 'description' in form_fields:
                    form_fields['description'].help_text = "⛰️ Маршрут, высота, сложность"
            elif 'Приключенческий' in category_name:
                if 'description' in form_fields:
                    form_fields['description'].help_text = "🚀 Экстремальные активности"
        
        return formset
    
    def get_extra(self, request, obj=None, **kwargs):
        """Создаем нужное количество дней"""
        if obj and obj.duration_days:
            if hasattr(obj, 'program') and obj.program:
                existing_days = obj.program.days.count()
                needed_days = obj.duration_days
                if existing_days < needed_days:
                    return needed_days - existing_days
            else:
                return obj.duration_days
        return 1


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    """ТУРЫ - МАКСИМАЛЬНО ПРОСТОЕ УПРАВЛЕНИЕ ДЛЯ МЕНЕДЖЕРОВ"""
    
    form = SimpleTourForm  # Используем упрощенную форму
    
    list_display = ['title', 'type', 'agency', 'transport', 'price_from', 'duration_days', 'has_program', 'main_image_preview', 'is_active', 'created_at']
    list_filter = ['is_active', 'type']  # Убрали agency из фильтров - теперь показываем только свои
    search_fields = ['title', 'description']  # Убрали agency__name - теперь показываем только свои
    inlines = [TourProgramInline]  # ВСЕ В ОДНОМ МЕСТЕ!  # Добавляем inline для программы тура
    
    fieldsets = (
        ('📋 Основная информация', {
            'fields': ('title', 'slug', 'description', 'type', 'is_active')
        }),
        ('🖼️ Медиафайлы', {
            'fields': ('main_image', 'main_image_preview'),
            'description': 'Загрузите основное изображение тура'
        }),
        ('💰 Цены и характеристики', {
            'fields': ('price_from', 'base_price', 'distance_from_tashkent_km', 'duration_days', 'duration_nights')
        }),
        ('🚌 Транспорт', {
            'fields': ('transport',),
            'description': 'Выберите основной вид транспорта для тура'
        }),
        ('📅 Сезонность тура', {
            'fields': ('season_start', 'season_end'),
            'description': 'Укажите период, когда тур доступен для бронирования. Например: с 01.04 по 31.10'
        }),
        ('📋 Программа тура', {
            'fields': ('program_info',),
            'description': '⬇️ ВСЯ ПРОГРАММА ТУРА В ОДНОМ БЛОКЕ НИЖЕ! ⬇️<br/>'
                          '✅ <strong>Общая информация программы</strong> (обзор, заметки)<br/>'
                          '✅ <strong>Программа по дням</strong> (каждый день отдельно)<br/>'
                          '✅ <strong>Управление активностями</strong> (прямые ссылки)<br/>'
                          '💡 <strong>Все в одном месте - никаких переходов!</strong>',
            'classes': ('wide',)
        }),
    )
    
    readonly_fields = ['main_image_preview', 'program_info']
    
    def get_queryset(self, request):
        """Показываем только туры своего агентства"""
        qs = super().get_queryset(request)
        
        # Если у пользователя есть профиль агентства - фильтруем по агентству
        if hasattr(request.user, 'agency_profile') and request.user.agency_profile:
            return qs.filter(agency=request.user.agency_profile.agency)
        
        # Для суперпользователей показываем все туры
        if request.user.is_superuser:
            return qs
            
        # Для остальных - пустой список
        return qs.none()
    
    def has_delete_permission(self, request, obj=None):
        """Старшие менеджеры могут удалять туры своего агентства"""
        if request.user.is_superuser:
            return True
            
        if hasattr(request.user, 'agency_profile') and request.user.agency_profile:
            # Проверяем роль
            if request.user.agency_profile.role == 'senior_manager':
                # Если удаляем конкретный тур - проверяем что он принадлежит агентству
                if obj and obj.agency != request.user.agency_profile.agency:
                    return False
                return True
                
        return False
    
    def main_image_preview(self, obj):
        """Предпросмотр главного изображения"""
        if obj.main_image and obj.main_image.file:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px;" />',
                obj.main_image.file.url
            )
        return "Нет изображения"
    
    main_image_preview.short_description = "Изображение"
    
    def program_info(self, obj):
        """Показывает информацию о программе тура"""
        if not obj.pk:  # Новый тур
            return format_html('<div style="padding: 10px; background: #e7f3ff; border: 1px solid #bee5eb; border-radius: 5px; color: #0c5460;">'
                             '<strong>ℹ️ Программа будет создана после сохранения тура</strong><br/>'
                             'Система автоматически создаст программу на основе выбранной категории.'
                             '</div>')
        
        if hasattr(obj, 'program') and obj.program:
            program = obj.program
            total_activities = sum(day.activities.count() for day in program.days.all())
            return format_html(
                '<div style="padding: 10px; background: #d4edda; border: 1px solid #c3e6cb; border-radius: 5px; color: #155724;">'
                '<strong>✅ Программа создана!</strong><br/>'
                '📅 Дней: {} | 🎯 Активностей: {} | 📋 Категория: {}<br/>'
                '<small>{}</small><br/>'
                '<a href="/tours/program/{}/" target="_blank" '
                'style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
                'color: white; padding: 8px 16px; text-decoration: none; border-radius: 20px; '
                'font-weight: 600; display: inline-block; margin-top: 5px;">'
                '🎨 Открыть красивую страницу программы</a>'
                '</div>',
                program.total_days,
                total_activities,
                obj.type.name if obj.type else 'Без категории',
                program.overview[:80] + '...' if len(program.overview) > 80 else program.overview,
                obj.id
            )
        else:
            return format_html(
                '<div style="padding: 10px; background: #fff3cd; border: 1px solid #ffeaa7; border-radius: 5px; color: #856404;">'
                '<strong>⚠️ Программа не создана</strong><br/>'
                'Нажмите кнопку ниже для создания программы.<br/>'
                '<a href="/tours/program/{}/" target="_blank" '
                'style="background: linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%); '
                'color: white; padding: 8px 16px; text-decoration: none; border-radius: 20px; '
                'font-weight: 600; display: inline-block; margin-top: 5px;">'
                '🚀 Создать программу тура</a>'
                '</div>',
                obj.id
            )
    program_info.short_description = "📋 Статус программы тура"
    
    def has_program(self, obj):
        """Показывает есть ли программа у тура"""
        return hasattr(obj, 'program') and obj.program is not None
    has_program.boolean = True
    has_program.short_description = "📋 Программа"

    def get_form(self, request, obj=None, **kwargs):
        """Передаем пользователя в форму для фильтрации медиафайлов"""
        form_class = super().get_form(request, obj, **kwargs)
        
        class FormWithUser(form_class):
            def __init__(self, *args, **kwargs):
                kwargs['user'] = request.user
                super().__init__(*args, **kwargs)
        
        return FormWithUser
    
    def save_model(self, request, obj, form, change):
        """Автоматически устанавливаем агентство и создаем программу"""
        if not change:  # Новый тур
            if hasattr(request.user, 'agency_profile') and request.user.agency_profile:
                obj.agency = request.user.agency_profile.agency
        
        super().save_model(request, obj, form, change)
        
        # Автоматически создаем умную программу тура на основе категории
        if not hasattr(obj, 'program') or obj.program is None:
            # Импортируем модели заранее для избежания UnboundLocalError
            from .models import TourProgram, TourProgramDay, TourProgramActivity
            
            try:
                # Импортируем функцию создания шаблонов из основного бэкенда
                import sys
                import os
                
                # Определяем правильный путь к основному бэкенду
                possible_paths = [
                    '/Users/macbookair/Desktop/CIRCLE/circle-backend',  # Полный путь
                    '/Users/macbookair/Desktop/circle-backend',         # Альтернативный путь
                    os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'circle-backend'))  # Относительный
                ]
                
                backend_path = None
                for path in possible_paths:
                    if os.path.exists(os.path.join(path, 'apps', 'tours', 'tour_templates.py')):
                        backend_path = path
                        break
                
                if not backend_path:
                    raise ImportError("Не найден путь к circle-backend с tour_templates.py")
                
                # Очищаем все пути к бэкендам из sys.path
                paths_to_remove = []
                for p in sys.path:
                    if 'circle-backend' in p or 'agency-backend' in p:
                        paths_to_remove.append(p)
                
                for p in paths_to_remove:
                    sys.path.remove(p)
                
                # Добавляем правильный путь в начало
                sys.path.insert(0, backend_path)
                
                from apps.tours.tour_templates import get_template_for_category
                
                # Получаем шаблон
                template = get_template_for_category(obj)
                
                # Создаем программу
                program = TourProgram.objects.create(
                    tour=obj,
                    overview=template.get_program_overview(),
                    important_notes=template.get_important_notes()
                )
                
                # Создаем дни программы
                day_templates = template.get_day_templates()
                for day_data in day_templates:
                    day = TourProgramDay.objects.create(
                        program=program,
                        **day_data
                    )
                    
                    # Создаем активности для дня
                    activity_templates = template.get_activity_templates(day_data['day_number'])
                    for activity_data in activity_templates:
                        TourProgramActivity.objects.create(
                            day=day,
                            **activity_data
                        )
                
                # Уведомляем пользователя об успехе
                try:
                    from django.contrib import messages
                    messages.success(
                        request, 
                        f'✅ Создана умная программа тура на основе категории "{obj.type.name if obj.type else "Базовая"}"'
                    )
                except:
                    pass  # Игнорируем ошибки сообщений при тестировании
                
            except Exception as e:
                # Fallback к базовой программе при ошибке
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
                
                # Уведомляем об использовании базового шаблона
                try:
                    from django.contrib import messages
                    messages.warning(
                        request, 
                        f'⚠️ Создана базовая программа (не удалось применить умный шаблон: {str(e)[:100]})'
                    )
                except:
                    pass  # Игнорируем ошибки сообщений при тестировании

@admin.register(TourCategory)
class TourCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name']

@admin.register(TourSession)
class TourSessionAdmin(admin.ModelAdmin):
    """СЕССИИ ТУРОВ - КОНКРЕТНЫЕ ДАТЫ И ЦЕНЫ"""
    
    form = SimpleTourSessionForm  # Используем упрощенную форму
    
    list_display = ['tour', 'date_start', 'date_end', 'capacity', 'available_seats', 'price_override', 'is_active']
    list_filter = ['date_start', 'is_active', 'tour__agency']
    search_fields = ['tour__title']
    
    fieldsets = (
        ('📅 Даты тура', {
            'fields': ('tour', 'date_start', 'date_end', 'is_active')
        }),
        ('👥 Участники и цены', {
            'fields': ('capacity', 'available_seats', 'price_override'),
            'description': 'Capacity = максимум участников, Available seats = свободные места, Price override = особая цена (если нужна)'
        }),
    )
    
    def get_queryset(self, request):
        """Показываем только сессии туров своего агентства"""
        qs = super().get_queryset(request)
        if hasattr(request.user, 'agency_profile'):
            return qs.filter(tour__agency=request.user.agency_profile.agency)
        return qs


@admin.register(TourGallery)
class TourGalleryAdmin(admin.ModelAdmin):
    """Галерея туров"""
    
    list_display = ['tour', 'media', 'media_preview']
    list_filter = ['tour__agency']
    search_fields = ['tour__title', 'media__title']
    readonly_fields = ['media_preview']
    
    def media_preview(self, obj):
        """Предпросмотр медиафайла"""
        if obj.media and obj.media.file:
            if obj.media.is_image:
                return format_html(
                    '<img src="{}" style="max-width: 100px; max-height: 100px;" />',
                    obj.media.file.url
                )
            elif obj.media.is_video:
                return format_html(
                    '<video style="max-width: 100px; max-height: 100px;" controls>'
                    '<source src="{}" type="video/mp4">'
                    '</video>',
                    obj.media.file.url
                )
        return "Нет файла"
    
    media_preview.short_description = "Предпросмотр"
    
    def get_queryset(self, request):
        """Показываем только галереи туров своего агентства"""
        qs = super().get_queryset(request)
        if hasattr(request.user, 'agency_profile'):
            return qs.filter(tour__agency=request.user.agency_profile.agency)
        return qs


@admin.register(TourStory)
class TourStoryAdmin(admin.ModelAdmin):
    """Сторисы туров"""
    
    list_display = ['tour', 'title', 'is_active', 'order', 'video_preview', 'image_preview']
    list_filter = ['is_active', 'tour__agency']
    search_fields = ['tour__title', 'title']
    readonly_fields = ['video_preview', 'image_preview', 'created_at', 'updated_at']
    
    fieldsets = (
        ('📱 Основная информация', {
            'fields': ('tour', 'title', 'description', 'order', 'is_active')
        }),
        ('🎬 Медиафайлы', {
            'fields': ('video', 'video_preview', 'image', 'image_preview'),
            'description': 'Загрузите видео или изображение для сториса'
        }),
        ('📅 Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def video_preview(self, obj):
        """Предпросмотр видео"""
        if obj.video and obj.video.file:
            return format_html(
                '<video style="max-width: 150px; max-height: 100px;" controls>'
                '<source src="{}" type="video/mp4">'
                '</video>',
                obj.video.file.url
            )
        return "Нет видео"
    
    def image_preview(self, obj):
        """Предпросмотр изображения"""
        if obj.image and obj.image.file:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px;" />',
                obj.image.file.url
            )
        return "Нет изображения"
    
    video_preview.short_description = "Видео"
    image_preview.short_description = "Изображение"
    
    def get_queryset(self, request):
        """Показываем только сторисы туров своего агентства"""
        qs = super().get_queryset(request)
        if hasattr(request.user, 'agency_profile'):
            return qs.filter(tour__agency=request.user.agency_profile.agency)
        return qs


# ===== АДМИНЫ ДЛЯ ПРОГРАММЫ ТУРА =====

# @admin.register(TourProgram) - УБРАНО! ВСЕ В ТУРЕ!
class TourProgramAdmin(admin.ModelAdmin):
    """ПРОГРАММЫ ТУРОВ - ДЕТАЛЬНОЕ УПРАВЛЕНИЕ"""
    
    list_display = ['tour', 'total_days', 'created_at', 'updated_at']
    list_filter = ['created_at', 'tour__type']
    search_fields = ['tour__title', 'overview']
    readonly_fields = ['created_at', 'updated_at', 'total_days']
    inlines = [TourProgramDayInline]
    
    fieldsets = (
        ('📋 Основная информация', {
            'fields': ('tour', 'overview', 'important_notes')
        }),
        ('📊 Статистика', {
            'fields': ('total_days',),
            'classes': ('collapse',)
        }),
        ('🕰️ Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def total_days(self, obj):
        return obj.total_days
    total_days.short_description = 'Количество дней'
    
    def get_queryset(self, request):
        """Показываем только программы туров своего агентства"""
        qs = super().get_queryset(request)
        if hasattr(request.user, 'agency_profile'):
            return qs.filter(tour__agency=request.user.agency_profile.agency)
        return qs
    
    def has_view_permission(self, request, obj=None):
        """Разрешаем просмотр программ своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.tour.agency == request.user.agency_profile.agency
        return False
    
    def has_change_permission(self, request, obj=None):
        """Разрешаем изменение программ своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.tour.agency == request.user.agency_profile.agency
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Разрешаем удаление программ своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.tour.agency == request.user.agency_profile.agency
        return False


@admin.register(TourProgramDay)
class TourProgramDayAdmin(admin.ModelAdmin):
    """ДНИ ПРОГРАММЫ ТУРОВ - ДЕТАЛЬНОЕ УПРАВЛЕНИЕ"""
    
    list_display = [
        'program_tour_title', 'day_number', 'title', 
        'duration_display', 'meals_display', 'difficulty_level'
    ]
    list_filter = [
        'difficulty_level', 'meals_included', 
        'program__tour__type'
    ]
    search_fields = [
        'program__tour__title', 'title', 'description',
        'starting_location', 'ending_location'
    ]
    readonly_fields = ['created_at', 'updated_at', 'duration_display', 'meals_display']
    inlines = [TourProgramActivityInline]
    
    fieldsets = (
        ('📋 Основная информация', {
            'fields': ('program', 'day_number', 'title', 'description')
        }),
        ('🕰️ Время', {
            'fields': (('start_time', 'end_time'), 'duration_display')
        }),
        ('📍 Места и транспорт', {
            'fields': (
                ('starting_location', 'ending_location'),
                'transport_info', 'distance_km'
            )
        }),
        ('🍽️ Питание и проживание', {
            'fields': ('meals_included', 'meals_display', 'accommodation_info')
        }),
        ('🖼️ Медиа и дополнительно', {
            'fields': ('main_image', 'difficulty_level')
        }),
        ('🕰️ Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def program_tour_title(self, obj):
        return obj.program.tour.title
    program_tour_title.short_description = 'Тур'
    program_tour_title.admin_order_field = 'program__tour__title'
    
    def get_queryset(self, request):
        """Показываем только дни программ туров своего агентства"""
        qs = super().get_queryset(request)
        if hasattr(request.user, 'agency_profile'):
            return qs.filter(program__tour__agency=request.user.agency_profile.agency)
        return qs
    
    def has_view_permission(self, request, obj=None):
        """Разрешаем просмотр дней программ своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.program.tour.agency == request.user.agency_profile.agency
        return False
    
    def has_change_permission(self, request, obj=None):
        """Разрешаем изменение дней программ своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.program.tour.agency == request.user.agency_profile.agency
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Разрешаем удаление дней программ своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.program.tour.agency == request.user.agency_profile.agency
        return False


@admin.register(TourProgramActivity)
class TourProgramActivityAdmin(admin.ModelAdmin):
    """АКТИВНОСТИ ПРОГРАММЫ ТУРОВ - ДЕТАЛЬНОЕ УПРАВЛЕНИЕ"""
    
    list_display = [
        'day_program_tour', 'day_number', 'order', 'time',
        'title', 'activity_type', 'duration_display', 'location'
    ]
    list_filter = [
        'activity_type', 'booking_required',
        'day__program__tour__type'
    ]
    search_fields = [
        'day__program__tour__title', 'title', 'description',
        'location', 'cost_info'
    ]
    readonly_fields = ['duration_display']
    
    fieldsets = (
        ('📋 Основная информация', {
            'fields': ('day', 'order', 'time', 'title', 'description')
        }),
        ('📍 Детали', {
            'fields': (
                'activity_type', 'location', 'duration_minutes', 
                'duration_display'
            )
        }),
        ('💰 Дополнительная информация', {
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
    
    def get_queryset(self, request):
        """Показываем только активности программ туров своего агентства"""
        qs = super().get_queryset(request)
        if hasattr(request.user, 'agency_profile'):
            return qs.filter(day__program__tour__agency=request.user.agency_profile.agency)
        return qs
    
    def has_view_permission(self, request, obj=None):
        """Разрешаем просмотр активностей своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.day.program.tour.agency == request.user.agency_profile.agency
        return False
    
    def has_change_permission(self, request, obj=None):
        """Разрешаем изменение активностей своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.day.program.tour.agency == request.user.agency_profile.agency
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Разрешаем удаление активностей своего агентства"""
        if obj is None:
            return True
        if hasattr(request.user, 'agency_profile'):
            return obj.day.program.tour.agency == request.user.agency_profile.agency
        return False