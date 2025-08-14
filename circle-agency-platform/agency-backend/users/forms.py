# Кастомные формы для Agency Users - максимальная простота для админов
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, AgencyClient, AgencyUserProfile
from agencies.models import TravelAgency
from datetime import date

class SimpleAgencyClientForm(forms.ModelForm):
    """Упрощенная форма для добавления клиентов (уже есть)"""
    
    def __init__(self, *args, **kwargs):
        # 🔧 ПОЛУЧАЕМ REQUEST ДЛЯ ВАЛИДАЦИИ ТЕЛЕФОНА
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
    
    class Meta:
        model = AgencyClient
        fields = [
            'first_name',
            'last_name',
            'phone',
            'gender',
            'birth_date',
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'Введите имя клиента', 'style': 'width: 300px;'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Введите фамилию клиента', 'style': 'width: 300px;'}),
            'phone': forms.TextInput(attrs={'placeholder': '+998901234567', 'style': 'width: 200px;'}),
            'birth_date': forms.DateInput(attrs={'type': 'date', 'placeholder': 'ГГГГ-ММ-ДД', 'style': 'width: 150px;'}),
        }
        help_texts = {
            'phone': "Формат: +998901234567",
            'birth_date': "Примерная дата рождения: ГГГГ-ММ-ДД",
            'gender': "Выберите пол клиента",
        }
        labels = {
            'birth_date': "Дата рождения (примерная)",
        }

    def clean_phone(self):
        """Проверка на дублирование телефона в рамках агентства"""
        phone = self.cleaned_data.get('phone')
        if phone:
            # Получаем агентство текущего пользователя
            if hasattr(self, 'request') and hasattr(self.request.user, 'agency_profile'):
                agency = self.request.user.agency_profile.agency
                
                # Проверяем есть ли уже клиент с таким телефоном в этом агентстве
                existing_client = AgencyClient.objects.filter(
                    agency=agency,
                    phone=phone
                ).exclude(pk=self.instance.pk if self.instance.pk else None).first()
                
                if existing_client:
                    raise forms.ValidationError(
                        f"⚠️ Клиент с номером {phone} уже существует в вашем агентстве: "
                        f"{existing_client.first_name} {existing_client.last_name}. "
                        f"Проверьте правильность номера или найдите существующего клиента."
                    )
        return phone
    
    def clean_birth_date(self):
        birth_date = self.cleaned_data.get('birth_date')
        if birth_date:
            today = date.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            if age < 18:
                raise forms.ValidationError("Клиент должен быть старше 18 лет.")
        return birth_date

class CreateManagerForm(forms.ModelForm):
    """ЕДИНАЯ ФОРМА: Создание менеджера с логином и паролем"""
    
    # Поля для создания User
    username = forms.CharField(
        max_length=150,
        label="👤 Логин",
        help_text="Уникальный логин для входа в систему (только латиница, цифры, знак подчеркивания)",
        widget=forms.TextInput(attrs={
            'placeholder': 'manager_ivan',
            'style': 'width: 300px;'
        })
    )
    
    password1 = forms.CharField(
        label="🔒 Пароль",
        help_text="Минимум 8 символов",
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Введите пароль',
            'style': 'width: 300px;'
        })
    )
    
    password2 = forms.CharField(
        label="🔒 Подтверждение пароля",
        help_text="Повторите пароль для подтверждения",
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Повторите пароль',
            'style': 'width: 300px;'
        })
    )
    
    first_name = forms.CharField(
        max_length=30,
        label="👨 Имя",
        widget=forms.TextInput(attrs={
            'placeholder': 'Иван',
            'style': 'width: 200px;'
        })
    )
    
    last_name = forms.CharField(
        max_length=30,
        label="👨 Фамилия",
        widget=forms.TextInput(attrs={
            'placeholder': 'Иванов',
            'style': 'width: 200px;'
        })
    )
    
    email = forms.EmailField(
        required=False,
        label="📧 Email (необязательно)",
        widget=forms.EmailInput(attrs={
            'placeholder': 'ivan@agency.uz',
            'style': 'width: 300px;'
        })
    )

    class Meta:
        model = AgencyUserProfile
        fields = ['agency', 'role', 'position', 'telegram_chat_id']  # 🔧 ВЕРНУЛИ ПОЛЕ AGENCY ДЛЯ СУПЕРПОЛЬЗОВАТЕЛЯ
        
        widgets = {
            'position': forms.TextInput(attrs={
                'placeholder': 'Менеджер по продажам',
                'style': 'width: 300px;'
            }),
            'telegram_chat_id': forms.TextInput(attrs={
                'placeholder': '@manager_ivan или ID',
                'style': 'width: 200px;'
            }),
        }
        help_texts = {
            'role': 'Выберите роль: manager (обычный менеджер) или senior_manager (старший менеджер)',
            'position': 'Должность в агентстве, например: "Менеджер по продажам"',
            'telegram_chat_id': 'Telegram для уведомлений (необязательно)',
        }
    
    # 🔧 ДОБАВЛЯЕМ ПОЛЕ AGENCY ВРУЧНУЮ, чтобы избежать конфликтов
    agency = forms.ModelChoiceField(
        queryset=None,  # Будет установлено в __init__
        required=False,  # Условно обязательное
        label="🏢 Агентство",
        help_text="Выберите агентство для нового менеджера",
        widget=forms.Select(attrs={'style': 'width: 300px;'})
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        # 🔧 ИМПОРТИРУЕМ МОДЕЛЬ АГЕНТСТВА ИЗ CIRCLE-BACKEND
        from django.apps import apps
        TravelAgency = apps.get_model('agencies', 'TravelAgency')
        
        # 🔧 УСТАНАВЛИВАЕМ QUERYSET ДЛЯ АГЕНТСТВА
        self.fields['agency'].queryset = TravelAgency.objects.all()
        
        # 🔧 ЛОГИКА ОТОБРАЖЕНИЯ ПОЛЕЙ
        user = getattr(self.request, 'user', None) if self.request else None
        
        print(f"🔍 DEBUG: Доступные поля в форме: {list(self.fields.keys())}")
        print(f"👤 DEBUG: Пользователь: {user}, is_superuser: {getattr(user, 'is_superuser', False)}")
        
        if user and user.is_superuser:
            # Для суперпользователя показываем выбор агентства
            self.fields['agency'].required = True
            self.fields['agency'].help_text = "⚠️ Выберите агентство для нового менеджера"
            print("👑 DEBUG: Показываем поле agency для суперпользователя")
        elif user and hasattr(user, 'agency_profile'):
            user_profile = user.agency_profile
            user_role = user_profile.role
            
            if user_role == 'senior_manager':
                # Старшие менеджеры могут создавать только обычных менеджеров
                self.fields['role'].choices = [('manager', 'Manager')]
                # Для старшего менеджера скрываем агентство (автоматически подставится)
                del self.fields['agency']
                print("👨‍💼 DEBUG: Скрываем поле agency для старшего менеджера")
        else:
            # Для всех остальных скрываем агентство
            del self.fields['agency']
            print("🚫 DEBUG: Скрываем поле agency для остальных пользователей")

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Пользователь с таким логином уже существует!")
        return username

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError("Пароли не совпадают!")
            if len(password1) < 8:
                raise forms.ValidationError("Пароль должен содержать минимум 8 символов!")
        
        return password2

    def clean_role(self):
        """Проверяем что в агентстве может быть только один старший менеджер"""
        role = self.cleaned_data.get('role')
        
        # 🔧 ПОЛУЧАЕМ АГЕНТСТВО ОТ ТЕКУЩЕГО ПОЛЬЗОВАТЕЛЯ
        if self.request and hasattr(self.request.user, 'agency_profile'):
            agency = self.request.user.agency_profile.agency
            
            # Проверка на уникальность старшего менеджера
            if role == 'senior_manager':
                existing_senior = AgencyUserProfile.objects.filter(
                    agency=agency, 
                    role='senior_manager'
                ).exists()
                
                if existing_senior:
                    raise forms.ValidationError(
                        f"В агентстве '{agency.name}' уже есть старший менеджер! "
                        "Может быть только один старший менеджер на агентство."
                    )
        
        return role

    def save(self, commit=True):
        """Создаем User + AgencyUserProfile одновременно"""
        from django.contrib.auth.models import Permission
        
        # Создаем пользователя
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password1'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            email=self.cleaned_data.get('email', ''),
            is_staff=True  # Разрешаем вход в админку
        )
        
        # Создаем профиль менеджера
        profile = super().save(commit=False)
        profile.user = user
        
        # 🔧 ОПРЕДЕЛЕНИЕ АГЕНТСТВА
        if self.request and hasattr(self.request.user, 'agency_profile'):
            # Старший менеджер создает менеджера в своем агентстве
            profile.agency = self.request.user.agency_profile.agency
        elif self.request and self.request.user.is_superuser:
            # Суперпользователь выбирает агентство из формы
            if 'agency' in self.cleaned_data and self.cleaned_data['agency']:
                profile.agency = self.cleaned_data['agency']
            else:
                raise forms.ValidationError("Суперпользователь должен выбрать агентство!")
        else:
            raise forms.ValidationError("Невозможно определить агентство для нового менеджера!")
        profile.is_active = True
        
        if commit:
            profile.save()
        
        # 🔐 НАСТРОЙКА ПРАВ ДЛЯ МЕНЕДЖЕРОВ
        if profile.role == 'manager':
            # Обычный менеджер - права на клиентов + БРОНИРОВАНИЯ!
            permissions = [
                'view_agencyclient', 'add_agencyclient', 'change_agencyclient',
                'view_tour', 'view_toursession',
                # ✅ ДОБАВЛЯЕМ ПРАВА НА БРОНИРОВАНИЯ!
                'view_booking', 'add_booking', 'change_booking',
            ]
            for perm_name in permissions:
                try:
                    perm = Permission.objects.get(codename=perm_name)
                    user.user_permissions.add(perm)
                except Permission.DoesNotExist:
                    print(f"⚠️ Право {perm_name} не найдено")
                    
        elif profile.role == 'senior_manager':
            # Старший менеджер - ПОЛНЫЕ ПРАВА!
            permissions = [
                'view_agencyclient', 'add_agencyclient', 'change_agencyclient', 'delete_agencyclient',
                'view_tour', 'add_tour', 'change_tour',
                'view_toursession', 'add_toursession', 'change_toursession',
                # ✅ ПОЛНЫЕ ПРАВА НА БРОНИРОВАНИЯ!
                'view_booking', 'add_booking', 'change_booking', 'delete_booking',
            ]
            for perm_name in permissions:
                try:
                    perm = Permission.objects.get(codename=perm_name)
                    user.user_permissions.add(perm)
                except Permission.DoesNotExist:
                    print(f"⚠️ Право {perm_name} не найдено")
        
        print(f"✅ Менеджер {user.username} создан с правами для роли {profile.role}")
        return profile