# Сериализаторы для аутентификации Agency Platform
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, AgencyUserProfile, AgencyClient


class LoginSerializer(serializers.Serializer):
    """Сериализатор для входа в Agency Platform"""
    username = serializers.CharField()
    password = serializers.CharField(style={'input_type': 'password'})

    def validate(self, data):
        username = data.get('username')
        password = data.get('password')

        if username and password:
            user = authenticate(username=username, password=password)
            if user:
                if not user.is_active:
                    raise serializers.ValidationError('Пользователь деактивирован')
                
                # Проверяем, есть ли у пользователя профиль агентства
                try:
                    agency_profile = user.agency_profile
                    if not agency_profile.is_active:
                        raise serializers.ValidationError('Профиль агентства деактивирован')
                except AgencyUserProfile.DoesNotExist:
                    raise serializers.ValidationError('У пользователя нет профиля агентства')
                
                data['user'] = user
                return data
            else:
                raise serializers.ValidationError('Неверный логин или пароль')
        else:
            raise serializers.ValidationError('Необходимо указать логин и пароль')


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор пользователя"""
    agency_profile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'agency_profile']

    def get_agency_profile(self, obj):
        try:
            profile = obj.agency_profile
            return {
                'agency_id': profile.agency.id,
                'agency_name': profile.agency.name,
                'role': profile.role,
                'position': profile.position,
            }
        except AgencyUserProfile.DoesNotExist:
            return None


class AgencyUserProfileSerializer(serializers.ModelSerializer):
    """Сериализатор профиля пользователя агентства"""
    user = UserSerializer(read_only=True)
    agency_name = serializers.CharField(source='agency.name', read_only=True)

    class Meta:
        model = AgencyUserProfile
        fields = [
            'id', 'user', 'agency', 'agency_name', 'role', 'position',
            'telegram_chat_id', 'notifications_email', 'notifications_telegram',
            'working_hours_start', 'working_hours_end', 'is_active',
            'created_at', 'last_activity'
        ]
        read_only_fields = ['created_at']


class AgencyClientSerializer(serializers.ModelSerializer):
    """Сериализатор клиента агентства"""
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    
    class Meta:
        model = AgencyClient
        fields = [
            'id', 'agency', 'created_by', 'created_by_name',
            'first_name', 'last_name', 'middle_name', 'phone', 'email',
            'telegram_username', 'birth_date', 'gender', 'address', 'city', 'country',
            'segment', 'notes', 'total_bookings', 'total_spent', 'is_active',
            'created_at', 'updated_at', 'last_contact_date'
        ]
        read_only_fields = ['id', 'total_bookings', 'total_spent', 'created_at', 'updated_at']

    def validate_phone(self, value):
        """Проверка уникальности телефона в рамках агентства"""
        agency = self.context['request'].user.agency_profile.agency
        if AgencyClient.objects.filter(agency=agency, phone=value).exclude(id=self.instance.id if self.instance else None).exists():
            raise serializers.ValidationError('Клиент с таким телефоном уже существует в вашем агентстве')
        return value