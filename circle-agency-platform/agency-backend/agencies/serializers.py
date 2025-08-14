# Сериализаторы для Agency Platform API
from rest_framework import serializers
from .models import TravelAgency


class TravelAgencySerializer(serializers.ModelSerializer):
    """Сериализатор для агентств в Agency Platform"""
    
    subscription_plan_display = serializers.CharField(source='get_subscription_plan_display', read_only=True)
    
    class Meta:
        model = TravelAgency
        fields = [
            'id', 'name', 'legal_name', 'description', 'is_active', 'is_verified',
            'tax_number', 'registration_number', 'contact_person', 'email', 
            'phone_number', 'website', 'address', 'city', 'country',
            'subscription_plan', 'subscription_plan_display', 'commission_percent',
            'api_key', 'telegram_bot_token', 'total_sales', 'total_tours', 
            'total_clients', 'average_rating', 'total_reviews', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'total_sales', 'total_tours', 'total_clients', 
                           'average_rating', 'total_reviews', 'created_at', 'updated_at']


class TravelAgencyListSerializer(serializers.ModelSerializer):
    """Упрощенный сериализатор для списка агентств"""
    
    class Meta:
        model = TravelAgency
        fields = ['id', 'name', 'is_active', 'is_verified', 'subscription_plan', 
                 'city', 'total_tours', 'average_rating']