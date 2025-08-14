# AGENCY PLATFORM - ТОЛЬКО ДЛЯ АГЕНТСТВ!
# НЕ ПОКАЗЫВАЕМ Circle Users - ЭТО РАЗНЫЕ СУЩНОСТИ!
from django.contrib import admin
from django.contrib import messages
from .models import AgencyUserProfile, AgencyClient
from .forms import SimpleAgencyClientForm, CreateManagerForm

print("🏢 === AGENCY PLATFORM ADMIN - МАКСИМАЛЬНАЯ ПРОСТОТА ===")
print("✅ Circle Users НЕ отображаются (разделение архитектуры)")
print("✅ AgencyClient - СУПЕР ПРОСТАЯ ФОРМА (5 полей)")
print("✅ Показываем только AgencyClient и AgencyUserProfile")

@admin.register(AgencyUserProfile)
class AgencyUserProfileAdmin(admin.ModelAdmin):
    """МЕНЕДЖЕРЫ АГЕНТСТВ - ЕДИНАЯ ФОРМА СОЗДАНИЯ"""
    
    list_display = ['user', 'agency', 'role', 'position', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'agency']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'agency__name']
    
    # Используем кастомную форму для добавления
    add_form = CreateManagerForm
    
    def get_form(self, request, obj=None, **kwargs):
        """Используем разные формы для добавления и редактирования"""
        if obj is None:  # Добавление нового менеджера
            kwargs['form'] = self.add_form
            form_class = super().get_form(request, obj, **kwargs)
            
            # 🔧 СОЗДАЕМ ЭКЗЕМПЛЯР ФОРМЫ С REQUEST
            class FormWithRequest(form_class):
                def __init__(self, *args, **kwargs):
                    kwargs['request'] = request  # Передаем request
                    super().__init__(*args, **kwargs)
            
            return FormWithRequest
        else:  # Редактирование существующего
            return super().get_form(request, obj, **kwargs)
    
    def get_fieldsets(self, request, obj=None):
        """Разные fieldsets для добавления и редактирования"""
        if obj is None:  # Добавление нового менеджера
            return (
                ('👤 Данные для входа', {
                    'fields': ('username', 'password1', 'password2'),
                    'description': 'Создайте логин и пароль для нового менеджера'
                }),
                ('📋 Личная информация', {
                    'fields': ('first_name', 'last_name', 'email')
                }),
                ('🏢 Роль в агентстве', {
                    'fields': ('role', 'position', 'telegram_chat_id') if not request.user.is_superuser else ('agency', 'role', 'position', 'telegram_chat_id'),
                    'description': 'Выберите роль и должность менеджера' + (' (выберите агентство)' if request.user.is_superuser else ' (агентство автоматически)')
                }),
            )
        else:  # Редактирование существующего
            return (
                ('Основная информация', {
                    'fields': ('user', 'agency', 'role', 'position')
                }),
                ('Контакты', {
                    'fields': ('telegram_chat_id', 'working_hours_start', 'working_hours_end')
                }),
                ('Статус', {
                    'fields': ('is_active',)
                }),
            )
    
    def get_readonly_fields(self, request, obj=None):
        """Только при редактировании делаем некоторые поля readonly"""
        if obj:  # Редактирование
            readonly = ['user', 'agency', 'created_at', 'updated_at']
            # Обычные менеджеры не могут менять роли
            if hasattr(request.user, 'agency_profile') and request.user.agency_profile.role == 'manager':
                readonly.append('role')
            return readonly
        return []
    
    def save_model(self, request, obj, form, change):
        """Обработка сохранения"""
        if not change:  # Новый менеджер
            # Форма уже создала User и установила все поля
            pass  
        super().save_model(request, obj, form, change)
        
        if not change:
            messages.success(request, f'✅ Менеджер {obj.user.username} успешно создан!')
    
    def get_queryset(self, request):
        """Показываем только менеджеров своего агентства"""
        qs = super().get_queryset(request)
        if hasattr(request.user, 'agency_profile'):
            return qs.filter(agency=request.user.agency_profile.agency)
        return qs
    
    def add_view(self, request, form_url='', extra_context=None):
        """Кастомизация страницы добавления"""
        extra_context = extra_context or {}
        extra_context['title'] = '👨‍💼 Добавить нового менеджера'
        extra_context['subtitle'] = 'Создайте логин, пароль и назначьте роль'
        return super().add_view(request, form_url, extra_context)


@admin.register(AgencyClient)
class AgencyClientAdmin(admin.ModelAdmin):
    """КЛИЕНТЫ АГЕНТСТВ - МАКСИМАЛЬНО ПРОСТОЕ ДОБАВЛЕНИЕ ДЛЯ МЕНЕДЖЕРОВ"""
    
    form = SimpleAgencyClientForm  # Используем кастомную форму
    
    list_display = ['full_name', 'phone', 'gender', 'birth_year', 'agency', 'created_at']
    list_filter = ['gender', 'agency', 'created_at']
    search_fields = ['first_name', 'last_name', 'phone']
    ordering = ['-created_at']
    
    # СУПЕР ПРОСТАЯ ФОРМА - ТОЛЬКО 5 ПОЛЕЙ!
    fields = [
        'first_name',    # 1) Имя
        'last_name',     # 2) Фамилия  
        'phone',         # 3) Номер телефона
        'gender',        # 4) Пол
        'birth_date',    # 5) Дата рождения
    ]
    
    def get_form(self, request, obj=None, **kwargs):
        """Кастомизируем форму для максимальной простоты менеджеров"""
        form = super().get_form(request, obj, **kwargs)
        
        # 🔧 ПЕРЕДАЕМ REQUEST В ФОРМУ ДЛЯ ВАЛИДАЦИИ ТЕЛЕФОНА
        form_instance = form
        original_init = form_instance.__init__
        def new_init(self, *args, **kwargs):
            kwargs['request'] = request  # Передаем request
            original_init(self, *args, **kwargs)
        form_instance.__init__ = new_init
        
        # Улучшаем поля для удобства менеджеров
        if 'first_name' in form.base_fields:
            form.base_fields['first_name'].widget.attrs.update({
                'placeholder': 'Введите имя клиента',
                'style': 'width: 300px;'
            })
        
        if 'last_name' in form.base_fields:
            form.base_fields['last_name'].widget.attrs.update({
                'placeholder': 'Введите фамилию клиента',
                'style': 'width: 300px;'
            })
            
        if 'phone' in form.base_fields:
            form.base_fields['phone'].widget.attrs.update({
                'placeholder': '+998901234567',
                'style': 'width: 200px;'
            })
            form.base_fields['phone'].help_text = "Формат: +998901234567"
        
        if 'birth_date' in form.base_fields:
            form.base_fields['birth_date'].widget.attrs.update({
                'placeholder': '1990-01-01',
                'style': 'width: 150px;'
            })
            form.base_fields['birth_date'].help_text = "Примерный год рождения: 1990-01-01"
            form.base_fields['birth_date'].label = "Дата рождения (примерная)"
        
        if 'gender' in form.base_fields:
            form.base_fields['gender'].help_text = "Выберите пол клиента"
        
        return form
    
    def save_model(self, request, obj, form, change):
        """Автоматически заполняем служебные поля"""
        if not change:  # Новый клиент
            # Устанавливаем агентство менеджера
            if hasattr(request.user, 'agency_profile'):
                obj.agency = request.user.agency_profile.agency
                obj.created_by = request.user
            
            # Устанавливаем значения по умолчанию
            obj.segment = 'new'  # Новый клиент
            obj.country = 'Узбекистан'  # По умолчанию
            obj.preferred_communication = 'phone'  # По умолчанию телефон
            
        super().save_model(request, obj, form, change)
    
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    full_name.short_description = "ФИО"
    
    def birth_year(self, obj):
        if obj.birth_date:
            return obj.birth_date.year
        return "—"
    birth_year.short_description = "Год рождения"