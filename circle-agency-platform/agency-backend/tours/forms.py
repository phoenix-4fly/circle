# Кастомные формы для Tours - упрощение для менеджеров
from django import forms
from .models import Tour, TourSession
import json

class SimpleTourForm(forms.ModelForm):
    """Упрощенная форма добавления тура для менеджеров"""
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # Фильтруем только изображения для main_image
        from media.models import Media
        from media.simple_modal_widget import SimpleModalMediaWidget
        
        # Базовый queryset для изображений
        queryset = Media.objects.filter(media_type='image', is_public=True)
        
        # Фильтруем по агентству пользователя если не суперпользователь
        if self.user:
            if not self.user.is_superuser and hasattr(self.user, 'agency_profile') and self.user.agency_profile:
                queryset = queryset.filter(agency=self.user.agency_profile.agency)
        
        self.fields['main_image'].queryset = queryset
        self.fields['main_image'].empty_label = "Выберите изображение..."
        
        # Используем простой модальный виджет с queryset
        self.fields['main_image'].widget = SimpleModalMediaWidget(
            media_type='image',
            queryset=queryset  # Передаем отфильтрованный queryset
        )
        
        # Галерея и видео временно отключены для отладки
        # TODO: Включить после исправления основного виджета
    
    # Сохранение галереи и видео временно отключено для отладки

    class Meta:
        model = Tour
        fields = [
            'title', 'slug', 'description', 'type',
            'price_from', 'base_price', 'distance_from_tashkent_km',
            'duration_days', 'duration_nights', 'transport',
            'main_image', 'season_start', 'season_end', 'is_active'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'style': 'width: 400px;', 'placeholder': 'Название тура'}),
            'slug': forms.TextInput(attrs={'style': 'width: 300px;', 'placeholder': 'samarkand-tour'}),
            'description': forms.Textarea(attrs={'rows': 6, 'style': 'width: 500px;', 'placeholder': 'Подробное описание тура...'}),
            'price_from': forms.NumberInput(attrs={'style': 'width: 150px;', 'placeholder': '450000'}),
            'base_price': forms.NumberInput(attrs={'style': 'width: 150px;', 'placeholder': '500000'}),
            'distance_from_tashkent_km': forms.NumberInput(attrs={'style': 'width: 100px;', 'placeholder': '300'}),
            'duration_days': forms.NumberInput(attrs={'style': 'width: 80px;', 'placeholder': '2'}),
            'duration_nights': forms.NumberInput(attrs={'style': 'width: 80px;', 'placeholder': '1'}),
            'season_start': forms.DateInput(attrs={'type': 'date', 'style': 'width: 150px;'}),
            'season_end': forms.DateInput(attrs={'type': 'date', 'style': 'width: 150px;'}),
            'transport': forms.Select(attrs={'style': 'width: 200px;'}),
        }
        help_texts = {
            'title': 'Краткое название тура (макс. 200 символов)',
            'slug': 'URL-адрес тура (только латиница, цифры, дефисы)',
            'description': 'Полное описание тура, достопримечательностей, программы',
            'price_from': 'Минимальная цена тура (в сумах)',
            'base_price': 'Базовая цена тура (в сумах)', 
            'distance_from_tashkent_km': 'Расстояние от Ташкента в километрах',
            'duration_days': 'Количество дней тура',
            'duration_nights': 'Количество ночей в туре',
            'main_image': 'Выберите главное изображение тура из загруженных медиафайлов',
            'season_start': 'Начало туристического сезона (когда тур доступен)',
            'season_end': 'Конец туристического сезона (когда тур НЕ доступен)',
        }
        labels = {
            'season_start': '📅 Сезон: начало',
            'season_end': '📅 Сезон: конец',
            'price_from': '💰 Цена от (сум)',
            'base_price': '💰 Базовая цена (сум)',
            'distance_from_tashkent_km': '📍 Расстояние (км)',
            'duration_days': '⏰ Дней',
            'duration_nights': '🌙 Ночей',
            'transport': '🚛 Транспорт',
            'main_image': '🖼️ Главное изображение',
        }

    # 🚛 ТРАНСПОРТ ТЕПЕРЬ ПРОСТОЕ ПОЛЕ - НЕ НУЖНЫ ДОПОЛНИТЕЛЬНЫЕ МЕТОДЫ

class SimpleTourSessionForm(forms.ModelForm):
    """Упрощенная форма для сессий туров"""
    
    class Meta:
        model = TourSession
        fields = ['tour', 'date_start', 'date_end', 'capacity', 'available_seats', 'price_override', 'is_active']
        widgets = {
            'date_start': forms.DateInput(attrs={'type': 'date'}),
            'date_end': forms.DateInput(attrs={'type': 'date'}),
            'capacity': forms.NumberInput(attrs={'style': 'width: 100px;', 'placeholder': '20'}),
            'available_seats': forms.NumberInput(attrs={'style': 'width: 100px;', 'placeholder': '20'}),
            'price_override': forms.NumberInput(attrs={'style': 'width: 150px;', 'placeholder': '500000'}),
        }
        help_texts = {
            'capacity': 'Максимальное количество участников',
            'available_seats': 'Доступные места (обычно = capacity)',
            'price_override': 'Особая цена для этой сессии (если отличается от базовой)',
            'date_start': 'Дата начала тура',
            'date_end': 'Дата окончания тура',
        }


class TourMediaForm(forms.ModelForm):
    """Форма для управления медиафайлами тура"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Фильтруем только изображения для main_image
        from media.models import Media
        self.fields['main_image'].queryset = Media.objects.filter(
            media_type='image', 
            is_public=True
        )
    
    class Meta:
        model = Tour
        fields = ['main_image']
        widgets = {
            'main_image': forms.Select(attrs={
                'style': 'width: 100%;',
                'class': 'form-control'
            }),
        }
        help_texts = {
            'main_image': 'Выберите главное изображение тура из загруженных медиафайлов'
        }