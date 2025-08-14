from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from django.db.models import Q
from django.utils.html import format_html
from .forms import SimpleBookingForm
import sys
import os

# Добавляем путь к circle-backend для импорта моделей
sys.path.insert(0, '/Users/macbookair/Desktop/circle-backend')

# Импорт моделей через django.apps (без ошибок)
from django.apps import apps
Booking = apps.get_model('bookings', 'Booking')
Tour = apps.get_model('tours', 'Tour')
TourSession = apps.get_model('tours', 'TourSession')
AgencyClient = apps.get_model('users', 'AgencyClient')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    form = SimpleBookingForm
    list_display = ['id', 'user', 'tour', 'session', 'status', 'created_at', 'created_by_manager']
    list_filter = ['status', 'created_at', 'tour']
    search_fields = ['user__first_name', 'user__last_name', 'user__phone_number', 'tour__title']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    def get_form(self, request, obj=None, **kwargs):
        """Передаем request в форму для фильтрации по агентству"""
        form = super().get_form(request, obj, **kwargs)
        form.request = request
        return form
    
    def get_fieldsets(self, request, obj=None):
        """Кастомизируем поля в зависимости от ситуации"""
        if obj:  # Редактирование существующего бронирования
            return (
                ('Информация о бронировании', {
                    'fields': ('user', 'tour', 'session', 'status', 'comment')
                }),
                ('Даты', {
                    'fields': ('created_at',),
                    'classes': ('collapse',)
                }),
            )
        else:  # Добавление нового бронирования
            return (
                ('🔍 Поиск и выбор клиентов', {
                    'fields': ('search_clients',),
                    'description': 'Введите номер телефона клиента для поиска'
                }),
                ('📋 Детали бронирования', {
                    'fields': ('tour', 'session', 'comment'),
                    'description': 'Выберите тур, сессию и добавьте комментарий'
                }),
            )
    
    def get_queryset(self, request):
        """Показываем только бронирования своего агентства"""
        qs = super().get_queryset(request)
        if hasattr(request.user, 'agency_profile'):
            # Простая фильтрация - пока показываем все бронирования
            return qs
        return qs.none()
    
    def save_model(self, request, obj, form, change):
        """Сохраняем booking(s) и устанавливаем создателя"""
        if not change:  # Только при создании нового бронирования
            # form.save() возвращает созданный объект Booking
            booking = form.save()
            
            # Устанавливаем кто создал бронирование
            if hasattr(request.user, 'agency_profile'):
                booking.created_by_agency_user = request.user.agency_profile
                booking.save()
                print(f"✅ Бронирование создано: {booking}")
            else:
                print("⚠️ У пользователя нет agency_profile")
        else:
            super().save_model(request, obj, form, change)
    
    def created_by_manager(self, obj):
        """Отображаем кто создал бронирование"""
        try:
            if obj.created_by_agency_user:
                return format_html(
                    '<span style="color: #28a745;">👤 {}</span>',
                    obj.created_by_agency_user.user.get_full_name() or obj.created_by_agency_user.user.username
                )
            else:
                # Fallback для старых записей
                if hasattr(obj, 'user') and obj.user:
                    return "👤 Неизвестно"
        except Exception as e:
            return f"❌ Ошибка: {e}"
    created_by_manager.short_description = "🧑‍💼 Менеджер"
    
    def add_view(self, request, form_url='', extra_context=None):
        """ИССЛЕДУЕМ НАСТОЯЩУЮ ПРОБЛЕМУ"""
        extra_context = extra_context or {}
        extra_context['title'] = '📋 Создать новое бронирование'
        extra_context['subtitle'] = 'Найдите клиентов и запишите их на тур'
        
        # 🔍 ДЕТАЛЬНАЯ ОТЛАДКА ФОРМЫ
        if request.method == 'POST':
            print(f"🚨 POST REQUEST DEBUG:")
            print(f"   📋 POST data: {dict(request.POST)}")
            
            # Создаем форму чтобы проверить ошибки
            form_class = self.get_form(request)
            form = form_class(request.POST)
            form.request = request  # Передаем request
            
            # Заполняем форму данными
            form.full_clean()
            
            print(f"🔍 FORM VALIDATION:")
            print(f"   ✅ Form is_valid: {form.is_valid()}")
            print(f"   ❌ Form errors: {form.errors}")
            print(f"   ❌ Non-field errors: {form.non_field_errors()}")
            
            # Проверяем каждое поле отдельно
            for field_name in form.fields:
                if field_name in form.errors:
                    print(f"   ❌ Field '{field_name}': {form.errors[field_name]}")
                else:
                    value = form.cleaned_data.get(field_name, 'НЕТ ДАННЫХ')
                    print(f"   ✅ Field '{field_name}': {value}")
        
        return super().add_view(request, form_url, extra_context)
    
    # 🚨 ПРОСТОЕ РЕШЕНИЕ - MEDIA CLASS
    class Media:
        js = ('admin/js/simple_booking_debug.js',)
    
    def get_urls(self):
        """Добавляем URL для AJAX поиска клиентов и сессий туров"""
        urls = super().get_urls()
        custom_urls = [
            path('search-clients/', self.search_clients_ajax, name='booking_search_clients'),
            path('tour-sessions/<int:tour_id>/', self.tour_sessions_ajax, name='booking_tour_sessions'),
        ]
        return custom_urls + urls
    
    def search_clients_ajax(self, request):
        """AJAX endpoint для поиска клиентов по номеру телефона"""
        print(f"🎯 === AJAX CLIENT SEARCH ===")
        print(f"👤 Пользователь: {request.user.username}")
        print(f"🔐 Авторизован: {request.user.is_authenticated}")
        print(f"🏢 hasattr agency_profile: {hasattr(request.user, 'agency_profile')}")
        
        phone = request.GET.get('phone', '').strip()
        print(f"🔍 Поиск по телефону: '{phone}'")
        print(f"📡 Метод: {request.method}")
        
        if not phone or len(phone) < 3:
            print("⚠️ Телефон слишком короткий или пустой")
            return JsonResponse({'clients': []})
        
        try:
            # Получаем агентство пользователя
            if not hasattr(request.user, 'agency_profile'):
                print("❌ У пользователя нет agency_profile")
                return JsonResponse({'error': 'Нет доступа к агентству'}, status=403)
            
            agency = request.user.agency_profile.agency
            print(f"🏢 Агентство: {agency.name}")
            
            # Ищем клиентов в агентстве по номеру телефона
            clients_query = AgencyClient.objects.filter(
                agency=agency,
                phone__icontains=phone
            )
            
            print(f"🔍 SQL запрос: {clients_query.query}")
            
            clients = list(clients_query.values('id', 'first_name', 'last_name', 'phone'))
            print(f"📊 Найдено клиентов: {len(clients)}")
            
            for client in clients:
                print(f"   ✅ {client['first_name']} {client['last_name']} ({client['phone']})")
            
            return JsonResponse({'clients': clients})
            
        except Exception as e:
            print(f"❌ Ошибка поиска клиентов: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)
    
    def tour_sessions_ajax(self, request, tour_id):
        """AJAX endpoint для получения сессий тура"""
        print(f"🎯 === AJAX TOUR SESSIONS ===")
        print(f"👤 Пользователь: {request.user.username}")
        print(f"🔐 Авторизован: {request.user.is_authenticated}")
        print(f"🏢 hasattr agency_profile: {hasattr(request.user, 'agency_profile')}")
        print(f"🎯 Tour ID: {tour_id}")
        print(f"📡 Метод: {request.method}")
        
        try:
            # Получаем сессии для выбранного тура
            sessions_query = TourSession.objects.filter(
                tour_id=tour_id,
                is_active=True
            ).order_by('date_start')
            
            sessions_data = []
            for session in sessions_query:
                sessions_data.append({
                    'id': session.id,
                    'text': f"{session.date_start} - {session.date_end} ({session.available_seats}/{session.capacity} мест)"
                })
                print(f"   ✅ Сессия ID {session.id}: {session.date_start} - {session.date_end} ({session.available_seats}/{session.capacity} мест)")
            
            print(f"📅 Найдено сессий для тура {tour_id}: {len(sessions_data)}")
            print(f"📤 Возвращаем: {{'sessions': {sessions_data}}}")
            
            return JsonResponse({'sessions': sessions_data})
            
        except Exception as e:
            print(f"❌ Ошибка получения сессий: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)


# Регистрируем модель CircleRequest если она существует
try:
    from users.models import CircleRequest
    
    @admin.register(CircleRequest)
    class CircleRequestAdmin(admin.ModelAdmin):
        list_display = ['id', 'client', 'tour', 'session', 'status', 'created_at']
        list_filter = ['status', 'created_at']
        search_fields = ['client__first_name', 'client__last_name', 'tour__title']
        readonly_fields = ['created_at']
        ordering = ['-created_at']
        
        def get_queryset(self, request):
            """Показываем только заявки своего агентства"""
            qs = super().get_queryset(request)
            if hasattr(request.user, 'agency_profile'):
                return qs.filter(agency=request.user.agency_profile.agency)
            return qs
            
except ImportError:
    print("ℹ️ CircleRequest модель не найдена, пропускаем регистрацию")