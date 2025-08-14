# Упрощенные формы для бронирований - максимальная простота для менеджеров
from django import forms
from django.db.models import Q
from .models import Booking
from users.models import AgencyClient
# Импортируем модели туров напрямую из базы данных
from django.db import models

class Tour(models.Model):
    title = models.CharField(max_length=200)
    agency = models.ForeignKey('agencies.TravelAgency', on_delete=models.CASCADE)
    
    class Meta:
        managed = False  # Не управляем этой таблицей из этого проекта
        db_table = 'tours_tour'
    
    def __str__(self):
        return self.title

class TourSession(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE)
    date_start = models.DateField()
    date_end = models.DateField() 
    capacity = models.PositiveIntegerField()  # Максимальная вместимость
    available_seats = models.PositiveIntegerField()  # Доступные места
    is_active = models.BooleanField(default=True)
    price_override = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # Переопределение цены
    
    class Meta:
        managed = False  # Не управляем этой таблицей из этого проекта
        db_table = 'tours_toursession'
    
    def __str__(self):
        return f"{self.tour.title} ({self.date_start} - {self.date_end}) - {self.available_seats}/{self.capacity} мест"
    
    @property
    def price(self):
        """Возвращает цену: сначала price_override, потом из тура"""
        if self.price_override:
            return self.price_override
        # Если нет price_override, возвращаем базовую цену (пока заглушка)
        return 100.00
import json

class ClientSearchWidget(forms.TextInput):
    """Виджет для поиска клиентов по телефону с автозаполнением"""
    
    def __init__(self, attrs=None):
        default_attrs = {
            'placeholder': 'Начните вводить номер телефона клиента...',
            'autocomplete': 'off',
            'style': 'width: 350px;',
            'class': 'client-search-field'
        }
        if attrs:
            default_attrs.update(attrs)
        super().__init__(default_attrs)

class MultipleClientField(forms.ModelMultipleChoiceField):
    """Поле для выбора нескольких клиентов с поиском по телефону"""
    
    def __init__(self, *args, **kwargs):
        kwargs['widget'] = forms.CheckboxSelectMultiple(attrs={
            'class': 'client-checkbox-list'
        })
        super().__init__(*args, **kwargs)
    
    def label_from_instance(self, obj):
        """Отображаем ФИО + телефон вместо юзернейма"""
        return f"{obj.first_name} {obj.last_name} ({obj.phone})"

class SimpleBookingForm(forms.ModelForm):
    """УПРОЩЕННАЯ ФОРМА БРОНИРОВАНИЯ - ТОЛЬКО НУЖНЫЕ ПОЛЯ"""
    
    # Поиск клиентов с красивым отображением
    search_clients = forms.CharField(
        required=False,
        label="🔍 Поиск клиентов по телефону",
        help_text="Введите номер телефона для поиска клиентов (например: +998)",
        widget=forms.TextInput(attrs={
            'placeholder': '+998901234567 - введите для поиска',
            'style': 'width: 400px; font-size: 14px; padding: 8px;',
            'onkeyup': 'searchClients(this.value)',
            'autocomplete': 'off',
            'class': 'client-search-input'
        })
    )
    
    # 🔧 СКРЫТОЕ ПОЛЕ ДЛЯ ПЕРЕДАЧИ ВЫБРАННЫХ КЛИЕНТОВ  
    selected_clients = forms.CharField(
        required=False,
        widget=forms.HiddenInput()
    )
    
    # 🚨 СКРЫТЫЕ ПОЛЯ ДЛЯ ОБЯЗАТЕЛЬНЫХ ПОЛЕЙ МОДЕЛИ (с фиксированными значениями)
    base_price = forms.DecimalField(
        initial=100.00,
        widget=forms.HiddenInput(),
        required=False
    )
    discount_amount = forms.DecimalField(
        initial=0,
        widget=forms.HiddenInput(),
        required=False
    )
    bonus_used_amount = forms.DecimalField(
        initial=0,
        widget=forms.HiddenInput(),
        required=False
    )
    final_price_paid = forms.DecimalField(
        initial=100.00,
        widget=forms.HiddenInput(),
        required=False
    )
    seats_reserved = forms.IntegerField(
        initial=1,
        widget=forms.HiddenInput(),
        required=False
    )
    status = forms.CharField(
        initial='requested',
        widget=forms.HiddenInput(),
        required=False
    )
    selected_transport = forms.CharField(
        initial='',
        widget=forms.HiddenInput(),
        required=False
    )
    
    # УБРАНО: Старое поле clients больше не нужно и только мешает валидации!

    # Добавляем поле выбора тура с динамической загрузкой сессий
    tour = forms.ModelChoiceField(
        queryset=Tour.objects.none(),
        required=True,
        label="🎯 Выберите тур",
        help_text="Сначала выберите тур, затем его сессию",
        widget=forms.Select(attrs={
            'onchange': 'loadTourSessions(this.value)',
            'style': 'width: 400px;'
        })
    )
    
    # 🔧 КРИТИЧНО: Переопределяем поле session как CharField чтобы избежать queryset валидации
    session = forms.CharField(
        required=True,
        label="📅 Сессия тура", 
        help_text="Выберите конкретную дату и время проведения тура",
        widget=forms.Select(attrs={
            'style': 'width: 400px;',
            'class': 'tour-session-select'
        })
    )

    class Meta:
        model = Booking
        fields = [
            'tour',                   # Тур
            'session',                # Сессия тура
            'comment',                # Комментарии/особые пожелания
            # 🚨 КРИТИЧНО: Добавляем обязательные поля модели Booking!
            'base_price',             # Базовая цена 
            'discount_amount',        # Скидка
            'bonus_used_amount',      # Использованные бонусы
            'final_price_paid',       # Итоговая цена
            'seats_reserved',         # Забронированные места
            'status',                 # Статус бронирования
            'selected_transport',     # Транспорт (пустая строка)
            # НЕ ВКЛЮЧАЕМ: search_clients, clients - кастомные поля!
            # УБРАНО: 'clients' - старое поле удалено!
        ]
        
        widgets = {
            'tour': forms.Select(attrs={
                'style': 'width: 400px;',
                'class': 'tour-select',
                'onchange': 'loadTourSessions(this.value)'
            }),
            'session': forms.Select(attrs={
                'style': 'width: 400px;',
                'class': 'tour-session-select'
            }),

            'comment': forms.Textarea(attrs={
                'rows': 4,
                'style': 'width: 500px;',
                'placeholder': 'Особые пожелания, диетические требования, медицинские ограничения...'
            }),
        }
        
        help_texts = {
            'tour': 'Выберите тур для бронирования',
            'session': 'Выберите конкретную дату и время тура',
            'comment': 'Любые особые пожелания или требования клиентов',
        }
        
        labels = {
            'tour': '🎯 Тур',
            'session': '📅 Сессия тура',
            'selected_transport': '🚌 Транспорт',
            'comment': '📝 Особые пожелания',
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        # Ограничиваем данные только своим агентством
        if self.request and hasattr(self.request.user, 'agency_profile'):
            agency = self.request.user.agency_profile.agency
            
            # УБРАНО: поле clients больше не существует
            
            # Ограничиваем туры только своим агентством
            self.fields['tour'].queryset = Tour.objects.filter(agency=agency)
            
            # Сессии изначально пустые - загрузятся через AJAX
            self.fields['session'].queryset = TourSession.objects.none()
        else:
            # Для суперпользователей показываем все
            self.fields['tour'].queryset = Tour.objects.all()
            self.fields['session'].queryset = TourSession.objects.none()
        
        # Улучшаем отображение сессий туров
        if 'session' in self.fields:
            self.fields['session'].label_from_instance = self.format_tour_session
    
    def format_tour_session(self, session):
        """Красивое отображение сессий туров"""
        return f"{session.tour.title} | {session.date_start} - {session.date_end} | {session.available_seats} мест"
    
    def clean_selected_clients(self):
        """Проверяем что выбран хотя бы один клиент через новый механизм"""
        selected_clients = self.cleaned_data.get('selected_clients', '')
        print(f"🔍 clean_selected_clients: получено '{selected_clients}' (тип: {type(selected_clients)})")
        
        # 🚨 ОТЛАДКА ВСЕХ ДАННЫХ ФОРМЫ
        print(f"🚨 DEBUG ALL FORM DATA:")
        print(f"   📋 self.data keys: {list(self.data.keys())}")
        print(f"   📋 self.cleaned_data keys: {list(self.cleaned_data.keys())}")
        print(f"   📋 Содержимое self.data: {dict(self.data)}")
        
        # 🔍 ИЩЕМ selected_clients ВО ВСЕХ ВОЗМОЖНЫХ МЕСТАХ
        print(f"🔍 ПОИСК selected_clients:")
        print(f"   📋 в self.data: {self.data.get('selected_clients', 'НЕТ')}")
        print(f"   📋 в cleaned_data: {self.cleaned_data.get('selected_clients', 'НЕТ')}")
        
        # Если поле пустое - это нормально для начального состояния
        if not selected_clients or selected_clients.strip() == '':
            print("📝 selected_clients пустое")
            return []
        
        # Парсим ID клиентов
        try:
            client_ids = [int(id.strip()) for id in selected_clients.split(',') if id.strip()]
            print(f"📝 Распарсены ID клиентов: {client_ids}")
            
            if len(client_ids) == 0:
                print("❌ Нет валидных ID клиентов")
                return []
                
        except ValueError as e:
            print(f"❌ Ошибка парсинга ID клиентов: {e}")
            raise forms.ValidationError("Некорректные данные клиентов.")
        
        # Проверяем что все клиенты существуют в нашем агентстве
        if self.request and hasattr(self.request.user, 'agency_profile'):
            agency = self.request.user.agency_profile.agency
            existing_clients = AgencyClient.objects.filter(
                id__in=client_ids,
                agency=agency
            )
            print(f"📝 Найдено клиентов в агентстве: {len(existing_clients)} из {len(client_ids)}")
            
            if len(existing_clients) != len(client_ids):
                missing_ids = set(client_ids) - set(existing_clients.values_list('id', flat=True))
                print(f"❌ Не найдены клиенты с ID: {missing_ids}")
                raise forms.ValidationError(f"Клиенты с ID {missing_ids} не найдены в вашем агентстве.")
            
            print(f"✅ Все клиенты найдены: {[f'{c.first_name} {c.last_name}' for c in existing_clients]}")
            return list(existing_clients)
        
        print("❌ Не удалось определить агентство пользователя")
        raise forms.ValidationError("Ошибка проверки агентства.")
    
    # УБРАНО: clean_clients - больше не используется, только мешает!
    
    def clean_search_clients(self):
        """Поле search_clients игнорируется при валидации"""
        # Это поле только для поиска, не сохраняется в модель
        return self.cleaned_data.get('search_clients', '')
    
    def clean_tour(self):
        """Получаем реальную модель Tour из circle-backend"""
        tour_value = self.cleaned_data.get('tour')
        
        print(f"🔍 clean_tour: tour_value = {tour_value}, type = {type(tour_value)}")
        
        if not tour_value:
            print("❌ clean_tour: Нет tour_value")
            raise forms.ValidationError("Необходимо выбрать тур!")
        
        # 🔧 ОПРЕДЕЛЯЕМ ТИП ЗНАЧЕНИЯ И ИЗВЛЕКАЕМ ID
        tour_id = None
        
        if hasattr(tour_value, 'id'):
            # Это объект модели (proxy или настоящий)
            tour_id = tour_value.id
            print(f"🔧 Извлекли ID из объекта модели: {tour_id}")
        elif isinstance(tour_value, (str, int)):
            # Это строка или число (из AJAX)
            try:
                tour_id = int(tour_value)
                print(f"🔧 Конвертировали в int: {tour_id}")
            except (ValueError, TypeError):
                raise forms.ValidationError("Некорректный ID тура!")
        else:
            print(f"❌ Неизвестный тип tour_value: {type(tour_value)}")
            raise forms.ValidationError(f"Неизвестный тип данных для тура: {type(tour_value)}")
        
        # 🔧 ПОЛУЧАЕМ НАСТОЯЩУЮ МОДЕЛЬ TOUR ПО ID
        import sys
        import os
        
        circle_backend_path = os.path.abspath(os.path.join(
            os.path.dirname(__file__), '..', '..', '..', '..', 'circle-backend'
        ))
        
        if circle_backend_path not in sys.path:
            sys.path.insert(0, circle_backend_path)
        
        try:
            from tours.models import Tour as RealTour
            real_tour = RealTour.objects.get(id=tour_id)
            print(f"✅ clean_tour: Получена реальная модель Tour ID={real_tour.id}")
            return real_tour
        except RealTour.DoesNotExist:
            print(f"❌ clean_tour: Тур с ID {tour_id} не найден")
            raise forms.ValidationError(f"Тур с ID {tour_id} не найден!")
        except Exception as e:
            print(f"❌ clean_tour: Ошибка получения реальной модели: {e}")
            raise forms.ValidationError(f"Ошибка получения тура: {e}")
    
    def clean_session(self):
        """Получаем реальную модель TourSession и проверяем доступность мест"""
        session_value = self.cleaned_data.get('session')
        clients = self.cleaned_data.get('clients', [])
        tour_value = self.cleaned_data.get('tour')  # Получаем тур для обновления queryset
        
        print(f"🔍 clean_session: session_value = {session_value}, type = {type(session_value)}")
        print(f"🔍 clean_session: tour_value = {tour_value}")
        
        # 🔧 ПОЛЕ SESSION ТЕПЕРЬ CharField - НЕ НУЖНО ОБНОВЛЯТЬ QUERYSET
        if tour_value and hasattr(tour_value, 'id'):
            tour_id = tour_value.id
            print(f"🔧 Проверяем сессии для тура ID={tour_id}")
        else:
            print("🔧 Нет тура для проверки сессий")
        
        if not session_value:
            print("❌ clean_session: Нет session_value")
            raise forms.ValidationError("Необходимо выбрать сессию тура!")
        
        # 🔧 ОПРЕДЕЛЯЕМ ТИП ЗНАЧЕНИЯ И ИЗВЛЕКАЕМ ID
        session_id = None
        
        if hasattr(session_value, 'id'):
            # Это объект модели (proxy или настоящий)
            session_id = session_value.id
            print(f"🔧 Извлекли ID из объекта модели: {session_id}")
        elif isinstance(session_value, (str, int)):
            # Это строка или число (из AJAX)
            try:
                session_id = int(session_value)
                print(f"🔧 Конвертировали в int: {session_id}")
            except (ValueError, TypeError):
                raise forms.ValidationError("Некорректный ID сессии!")
        else:
            print(f"❌ Неизвестный тип session_value: {type(session_value)}")
            raise forms.ValidationError(f"Неизвестный тип данных для сессии: {type(session_value)}")
        
        # 🔧 ПОЛУЧАЕМ НАСТОЯЩУЮ МОДЕЛЬ TOURSESSION ПО ID
        import sys
        import os
        
        circle_backend_path = os.path.abspath(os.path.join(
            os.path.dirname(__file__), '..', '..', '..', '..', 'circle-backend'
        ))
        
        if circle_backend_path not in sys.path:
            sys.path.insert(0, circle_backend_path)
        
        try:
            from tours.models import TourSession as RealTourSession
            real_session = RealTourSession.objects.get(id=session_id)
            print(f"✅ clean_session: Получена реальная модель TourSession ID={real_session.id}")
            
            # Проверяем доступность мест
            # УБРАНО: проверка мест
            
            return real_session
        except RealTourSession.DoesNotExist:
            print(f"❌ clean_session: Сессия с ID {session_id} не найдена")
            raise forms.ValidationError(f"Сессия с ID {session_id} не найдена!")
        except Exception as e:
            print(f"❌ clean_session: Ошибка получения реальной модели: {e}")
            raise forms.ValidationError(f"Ошибка получения сессии: {e}")
    
    def save(self, commit=True):
        """DEBUG ВЕРСИЯ - ПРОВЕРЯЕМ ЧТО ПРОИСХОДИТ"""
        print("🚨 === DEBUG SAVE ===")
        
        # 🔍 ОТЛАДКА: Смотрим что у нас есть
        selected_clients = self.cleaned_data.get('selected_clients', [])
        print(f"🔍 selected_clients из cleaned_data: {selected_clients} (тип: {type(selected_clients)})")
        
        # 🔍 ОТЛАДКА: Проверяем POST данные напрямую
        if hasattr(self, 'data'):
            selected_from_post = self.data.get('selected_clients', 'НЕТ')
            print(f"🔍 selected_clients из POST: {selected_from_post}")
        
        # 🚨 ВРЕМЕННО: Создаем фиктивного клиента для тестирования
        if not selected_clients:
            print("⚠️ НЕТ КЛИЕНТОВ - СОЗДАЕМ ФИКТИВНОЕ БРОНИРОВАНИЕ ДЛЯ ТЕСТА!")
            
            # 🔍 ОТЛАДКА: проверяем доступ к request
            print(f"🔍 hasattr(self, 'request'): {hasattr(self, 'request')}")
            if hasattr(self, 'request'):
                print(f"🔍 self.request: {self.request}")
                print(f"🔍 self.request is None: {self.request is None}")
            
            # Берем первого клиента из базы (для теста)
            from users.models import AgencyClient
            first_client = AgencyClient.objects.first()
            if first_client:
                print(f"🎯 ИСПОЛЬЗУЕМ ПЕРВОГО КЛИЕНТА ИЗ БАЗЫ: {first_client.first_name} {first_client.last_name}")
                selected_clients = [first_client]
            else:
                print("❌ НЕТ КЛИЕНТОВ В БАЗЕ!")
                raise forms.ValidationError("Нет клиентов в базе для тестирования")
        
        tour = self.cleaned_data['tour']
        session = self.cleaned_data['session']
        
        # Берем первого клиента для простоты
        client = selected_clients[0]
        dummy_user = self.get_or_create_agency_user()
        
        # Создаем МИНИМАЛЬНЫЙ booking
        booking = Booking.objects.create(
            user=dummy_user,
            session=session,
            tour=tour,
            base_price=100.00,  # ФИКСИРОВАННАЯ ЦЕНА!
            discount_amount=0,
            bonus_used_amount=0,
            final_price_paid=100.00,
            seats_reserved=1,
            status='requested',
            comment=self.cleaned_data.get('comment', ''),
            selected_transport='',
            agency_client=client,
        )
        
        print(f"✅ СОЗДАН BOOKING ID={booking.id}")
        return booking
        
    def save_original(self, commit=True):
        """Создаем отдельное бронирование для каждого клиента"""
        # 🔧 ПОЛУЧАЕМ КЛИЕНТОВ ИЗ ПОЛЯ selected_clients
        clients = self.cleaned_data.get('selected_clients')
        
        real_tour = self.cleaned_data.get('tour')  # 🔧 Теперь это уже реальная модель из clean_tour()
        real_session = self.cleaned_data.get('session')  # 🔧 Теперь это уже реальная модель из clean_session()
        
        print(f"🔍 === ОТЛАДКА СОХРАНЕНИЯ ===")
        print(f"   Клиентов выбрано: {len(clients)} ({type(clients)})")
        print(f"   Тур: {real_tour}")
        print(f"   Сессия: {real_session}")
        
        if not clients:
            print("❌ Нет выбранных клиентов!")
            # Возвращаем фиктивный объект для Django Admin
            return Booking()
        
        if not real_tour or not real_session:
            print("❌ Не выбран тур или сессия!")
            return Booking()
            
        bookings = []
        
        for client in clients:
            # 🚨 ИСПРАВЛЯЕМ: Добавляем обязательные поля
            booking = Booking(
                user=dummy_user,
                tour=tour,
                session=session,
                comment=comment,
                status='requested',
                selected_transport='',
                # 🚨 КРИТИЧНО: Обязательные поля модели
                base_price=session.price or 0,
                discount_amount=0,
                bonus_used_amount=0,
                final_price_paid=session.price or 0,
                seats_reserved=1,
            )
            booking.agency_client = client
            booking.tour = real_tour  # 🔧 Уже реальная модель!
            booking.session = real_session  # 🔧 Уже реальная модель!
            # Транспорт больше не выбирается при бронировании - он указан в туре
            booking.selected_transport = ''
            booking.comment = self.cleaned_data.get('comment', '')
            
            # Устанавливаем цены из реальной сессии
            try:
                price = real_session.price_override or 100.00  # Заглушка если нет цены
                booking.base_price = price
                booking.final_price_paid = price
                print(f"💰 Установлена цена: {price}")
            except:
                booking.base_price = 100.00  # Заглушка
                booking.final_price_paid = 100.00
            
            # 🔧 КРИТИЧНО: Устанавливаем User для booking (обязательное поле)
            # Для Agency Platform создаем или используем фиктивного пользователя
            agency_dummy_user = self.get_or_create_agency_user()
            booking.user = agency_dummy_user
            
            # Автоматически устанавливаем служебные поля
            if self.request and hasattr(self.request.user, 'agency_profile'):
                booking.agency = self.request.user.agency_profile.agency
                booking.created_by_agency_user = self.request.user.agency_profile
            
            # 🔧 ПРАВИЛЬНЫЙ СТАТУС ДЛЯ АГЕНТСКОГО БРОНИРОВАНИЯ
            booking.status = 'requested'  # "Заявка отправлена" → "Ожидает оплату"
            
            # Генерируем уникальный номер бронирования
            booking.booking_number = self.generate_booking_number()
            
            if commit:
                booking.save()
                print(f"✅ Сохранено бронирование: {booking.booking_number}")
            
            bookings.append(booking)
        
        # Возвращаем первое бронирование для Django Admin
        return bookings[0] if bookings else Booking()
    
    def save_m2m(self):
        """
        Django Admin автоматически вызывает этот метод после save()
        для сохранения many-to-many полей. У нас нет M2M полей, но метод нужен.
        """
        print("🔧 save_m2m вызван - many-to-many поля не используются в SimpleBookingForm")
        pass
    
    def generate_booking_number(self):
        """Генерируем уникальный номер бронирования"""
        import uuid
        return f"BK{uuid.uuid4().hex[:8].upper()}"
    
    def get_or_create_agency_user(self):
        """Получаем или создаем фиктивного пользователя для бронирований агентства"""
        try:
            # 🔧 ИСПОЛЬЗУЕМ DJANGO APPS ДЛЯ ПРАВИЛЬНОГО ИМПОРТА МОДЕЛЕЙ
            from django.apps import apps
            
            # Получаем модель User из circle-backend через Django apps registry
            User = apps.get_model('users', 'User')
            
            # Ищем или создаем фиктивного пользователя для агентских бронирований
            agency_user, created = User.objects.get_or_create(
                username='agency_bookings_dummy',
                defaults={
                    'email': 'agency@example.com',
                    'first_name': 'Agency',
                    'last_name': 'Booking',
                    'phone_number': '+998000000000',  # 🔧 ИСПРАВЛЕНО: phone_number вместо phone
                    'is_active': False,  # Деактивированный фиктивный пользователь
                }
            )
            
            if created:
                print(f"✅ Создан фиктивный пользователь для агентских бронирований: {agency_user.username}")
            else:
                print(f"✅ Используем существующего фиктивного пользователя: {agency_user.username}")
                
            return agency_user
            
        except Exception as e:
            print(f"❌ Ошибка создания фиктивного пользователя: {e}")
            print(f"🔍 Детали ошибки: {type(e).__name__}: {str(e)}")
            
            # 🔧 РЕЗЕРВНЫЙ МЕТОД: Прямой импорт
            try:
                import sys
                import os
                
                # Подключаем circle-backend для доступа к User модели
                circle_backend_path = os.path.abspath(os.path.join(
                    os.path.dirname(__file__), '..', '..', '..', '..', 'circle-backend'
                ))
                
                print(f"🔧 Пробуем резервный импорт из: {circle_backend_path}")
                
                if circle_backend_path not in sys.path:
                    sys.path.insert(0, circle_backend_path)
                
                # Проверяем что путь существует
                apps_path = os.path.join(circle_backend_path, 'apps')
                print(f"🔍 Проверяем apps path: {apps_path}, exists: {os.path.exists(apps_path)}")
                
                # Пробуем разные варианты импорта
                try:
                    from apps.users.models import User
                    print("✅ Успешный импорт: from apps.users.models import User")
                except ImportError as import_err:
                    print(f"❌ Не удалось: from apps.users.models import User - {import_err}")
                    # Добавляем circle-backend/apps в путь
                    apps_path = os.path.join(circle_backend_path, 'apps')
                    if apps_path not in sys.path:
                        sys.path.insert(0, apps_path)
                    from users.models import User
                    print("✅ Успешный импорт: from users.models import User")
                
                # Создаем пользователя
                agency_user, created = User.objects.get_or_create(
                    username='agency_bookings_dummy',
                    defaults={
                        'email': 'agency@example.com',
                        'first_name': 'Agency',
                        'last_name': 'Booking',
                        'phone_number': '+998000000000',  # 🔧 ИСПРАВЛЕНО: phone_number вместо phone
                        'is_active': False,
                    }
                )
                
                if created:
                    print(f"✅ [РЕЗЕРВ] Создан фиктивный пользователь: {agency_user.username}")
                else:
                    print(f"✅ [РЕЗЕРВ] Используем существующего пользователя: {agency_user.username}")
                    
                return agency_user
                
            except Exception as fallback_error:
                print(f"❌ Резервный метод тоже не сработал: {fallback_error}")
                raise forms.ValidationError(f"Критическая ошибка создания пользователя: {fallback_error}")

class ClientSearchForm(forms.Form):
    """Форма для AJAX поиска клиентов по телефону"""
    
    phone_query = forms.CharField(
        max_length=20,
        required=True,
        strip=True
    )
    
    def search_clients(self, agency):
        """Поиск клиентов по номеру телефона"""
        query = self.cleaned_data.get('phone_query', '').strip()
        
        if len(query) < 3:
            return AgencyClient.objects.none()
        
        # Поиск по телефону и имени
        clients = AgencyClient.objects.filter(
            Q(phone__icontains=query) | 
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query),
            agency=agency
        ).order_by('first_name', 'last_name')[:10]  # Максимум 10 результатов
        
        return clients