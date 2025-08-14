# Админка для реферальной системы
from django.contrib import admin
from .models import ReferralPartner, ReferralBonus, WithdrawalRequest


@admin.register(ReferralPartner)
class ReferralPartnerAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'commission_percentage', 'total_earned', 'total_withdrawn', 'is_active']
    list_filter = ['is_active', 'commission_percentage', 'created_at']
    search_fields = ['user__username', 'user__email', 'code']
    readonly_fields = ['total_earned', 'total_withdrawn', 'created_at', 'updated_at']


@admin.register(ReferralBonus)
class ReferralBonusAdmin(admin.ModelAdmin):
    list_display = ['partner', 'amount', 'status', 'available_at', 'created_at']
    list_filter = ['status', 'available_at', 'created_at']
    search_fields = ['partner__user__username', 'partner__code']
    readonly_fields = ['created_at']


@admin.register(WithdrawalRequest)
class WithdrawalRequestAdmin(admin.ModelAdmin):
    list_display = ['partner', 'amount', 'status', 'created_at', 'approved_at', 'paid_at']
    list_filter = ['status', 'created_at', 'approved_at', 'paid_at']
    search_fields = ['partner__user__username', 'partner__code', 'card_number']
    readonly_fields = ['created_at']
    
    actions = ['approve_requests', 'mark_as_paid']
    
    def approve_requests(self, request, queryset):
        queryset.update(status='approved')
        self.message_user(request, f"Одобрено {queryset.count()} заявок")
    approve_requests.short_description = "Одобрить выбранные заявки"
    
    def mark_as_paid(self, request, queryset):
        queryset.update(status='paid')
        self.message_user(request, f"Помечено как выплачено {queryset.count()} заявок")
    mark_as_paid.short_description = "Пометить как выплачено"