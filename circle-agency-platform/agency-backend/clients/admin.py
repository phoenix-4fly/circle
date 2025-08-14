from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Count, Sum
from .models import Client


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = [
        'full_name_display',
        'phone',
        'email',
        'agency',
        'segment',
        'total_bookings',
        'total_spent_display',
        'last_contact_display',
        'is_active'
    ]
    
    list_filter = [
        'agency',
        'segment',
        'gender',
        'is_active',
        'is_blacklisted',
        'marketing_consent',
        'preferred_communication',
        'city',
        'created_at'
    ]
    
    search_fields = [
        'first_name',
        'last_name',
        'middle_name',
        'phone',
        'email',
        'telegram_username',
        'passport_number'
    ]
    
    list_editable = [
        'is_active',
        'segment'
    ]
    
    readonly_fields = [
        'id',
        'created_at',
        'updated_at',
        'total_bookings',
        'total_spent',
        'age_display',
        'days_since_last_contact_display',
        'days_since_last_booking_display'
    ]
    
    fieldsets = (
        ('Основная информация', {
            'fields': (
                'agency',
                'created_by',
                'first_name',
                'last_name',
                'middle_name',
                'birth_date',
                'age_display',
                'gender'
            )
        }),
        ('Контактная информация', {
            'fields': (
                'phone',
                'email',
                'telegram_username',
                'whatsapp',
                'preferred_communication'
            )
        }),
        ('Адрес', {
            'fields': (
                'address',
                'city',
                'country'
            ),
            'classes': ('collapse',)
        }),
        ('Документы', {
            'fields': (
                'passport_number',
                'passport_issued_date',
                'passport_issued_by'
            ),
            'classes': ('collapse',)
        }),
        ('CRM информация', {
            'fields': (
                'segment',
                'notes',
                'last_contact_date',
                'days_since_last_contact_display'
            )
        }),
        ('Статистика', {
            'fields': (
                'total_bookings',
                'total_spent',
                'last_booking_date',
                'days_since_last_booking_display'
            ),
            'classes': ('collapse',)
        }),
        ('Согласия', {
            'fields': (
                'marketing_consent',
                'data_processing_consent'
            ),
            'classes': ('collapse',)
        }),
        ('Статусы', {
            'fields': (
                'is_active',
                'is_blacklisted'
            )
        }),
        ('Системная информация', {
            'fields': (
                'id',
                'created_at',
                'updated_at'
            ),
            'classes': ('collapse',)
        })
    )
    
    actions = [
        'activate_clients',
        'deactivate_clients',
        'update_segments',
        'update_statistics',
        'mark_as_contacted'
    ]
    
    def get_queryset(self, request):
        """Фильтрация по агентству для не-суперадминов"""
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        elif hasattr(request.user, 'agency'):
            return qs.filter(agency=request.user.agency)
        return qs.none()
    
    def full_name_display(self, obj):
        """Отображение полного имени"""
        return obj.full_name
    full_name_display.short_description = 'Полное имя'
    
    def total_spent_display(self, obj):
        """Отображение общей суммы покупок"""
        if obj.total_spent > 0:
            return format_html(
                '<strong>{:,.0f} сум</strong>',
                obj.total_spent
            )
        return "0 сум"
    total_spent_display.short_description = 'Общая сумма'
    
    def last_contact_display(self, obj):
        """Отображение последнего контакта"""
        if obj.last_contact_date:
            days_ago = (timezone.now() - obj.last_contact_date).days
            if days_ago > 30:
                color = 'red'
            elif days_ago > 7:
                color = 'orange'
            else:
                color = 'green'
            
            return format_html(
                '<span style="color: {};">{} дн. назад</span>',
                color,
                days_ago
            )
        return "Никогда"
    last_contact_display.short_description = 'Последний контакт'
    
    def age_display(self, obj):
        """Отображение возраста"""
        if obj.age:
            return f"{obj.age} лет"
        return "Не указан"
    age_display.short_description = 'Возраст'
    
    def days_since_last_contact_display(self, obj):
        """Дни с последнего контакта"""
        if obj.days_since_last_contact:
            return f"{obj.days_since_last_contact} дней"
        return "Нет данных"
    days_since_last_contact_display.short_description = 'Дней с последнего контакта'
    
    def days_since_last_booking_display(self, obj):
        """Дни с последнего бронирования"""
        if obj.days_since_last_booking:
            return f"{obj.days_since_last_booking} дней"
        return "Нет бронирований"
    days_since_last_booking_display.short_description = 'Дней с последнего бронирования'
    
    def activate_clients(self, request, queryset):
        """Активировать выбранных клиентов"""
        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f'Активировано {updated} клиентов.'
        )
    activate_clients.short_description = "Активировать выбранных клиентов"
    
    def deactivate_clients(self, request, queryset):
        """Деактивировать выбранных клиентов"""
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f'Деактивировано {updated} клиентов.'
        )
    deactivate_clients.short_description = "Деактивировать выбранных клиентов"
    
    def update_segments(self, request, queryset):
        """Обновить сегменты клиентов"""
        for client in queryset:
            client.set_segment_based_on_activity()
        self.message_user(
            request,
            f'Обновлены сегменты для {queryset.count()} клиентов.'
        )
    update_segments.short_description = "Обновить сегменты клиентов"
    
    def update_statistics(self, request, queryset):
        """Обновить статистику клиентов"""
        for client in queryset:
            client.update_statistics()
        self.message_user(
            request,
            f'Обновлена статистика для {queryset.count()} клиентов.'
        )
    update_statistics.short_description = "Обновить статистику клиентов"
    
    def mark_as_contacted(self, request, queryset):
        """Отметить как "связались сегодня" """
        for client in queryset:
            client.update_last_contact()
        self.message_user(
            request,
            f'Обновлена дата контакта для {queryset.count()} клиентов.'
        )
    mark_as_contacted.short_description = "Отметить как \"связались сегодня\""