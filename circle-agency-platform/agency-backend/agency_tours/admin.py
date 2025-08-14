from django.contrib import admin
from .models import AgencyTourExtension


@admin.register(AgencyTourExtension)
class AgencyTourExtensionAdmin(admin.ModelAdmin):
    list_display = ['tour_id', 'show_in_circle', 'status', 'created_at']
    list_filter = ['show_in_circle', 'status', 'created_at']
    search_fields = ['tour_id', 'internal_code']
    list_editable = ['show_in_circle', 'status']