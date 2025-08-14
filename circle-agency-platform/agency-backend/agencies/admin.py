# Упрощенная админка для agencies
from django.contrib import admin
from .models import TravelAgency

@admin.register(TravelAgency)
class TravelAgencyAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'subscription_plan', 'is_verified']
    list_filter = ['is_active', 'subscription_plan', 'is_verified']
    search_fields = ['name', 'email']
    readonly_fields = ['created_at', 'updated_at']