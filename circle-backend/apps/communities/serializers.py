from rest_framework import serializers
from .models import Community, CommunityMembership, CommunityChat
from apps.users.serializers import SphereSerializer, SpecializationSerializer, UserShortSerializer


class CommunitySerializer(serializers.ModelSerializer):
    """Краткий сериализатор сообщества для списков"""
    sphere = SphereSerializer(read_only=True)
    specialization = SpecializationSerializer(read_only=True)
    members_count = serializers.SerializerMethodField()
    active_chats = serializers.SerializerMethodField()
    
    class Meta:
        model = Community
        fields = [
            'id', 'name', 'description', 'avatar', 'sphere', 'specialization',
            'members_count', 'active_chats', 'created_at', 'updated_at'
        ]
    
    def get_members_count(self, obj):
        """Количество участников сообщества"""
        return obj.members.count()
    
    def get_active_chats(self, obj):
        """Количество активных чатов (пока возвращаем 1)"""
        return 1  # Пока у каждого сообщества один чат


class CommunityDetailSerializer(CommunitySerializer):
    """Подробный сериализатор сообщества"""
    members = UserShortSerializer(many=True, read_only=True)
    recent_members = serializers.SerializerMethodField()
    user_membership = serializers.SerializerMethodField()
    
    class Meta:
        model = Community
        fields = [
            'id', 'name', 'description', 'avatar', 'sphere', 'specialization',
            'members_count', 'active_chats', 'members', 'recent_members',
            'user_membership', 'created_at', 'updated_at'
        ]
    
    def get_recent_members(self, obj):
        """Последние присоединившиеся участники"""
        recent_memberships = CommunityMembership.objects.filter(
            community=obj
        ).select_related('user').order_by('-joined_at')[:10]
        
        return UserShortSerializer([m.user for m in recent_memberships], many=True).data
    
    def get_user_membership(self, obj):
        """Информация о членстве текущего пользователя"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        
        try:
            membership = CommunityMembership.objects.get(
                user=request.user,
                community=obj
            )
            return {
                'role': membership.role,
                'joined_at': membership.joined_at,
                'is_member': True
            }
        except CommunityMembership.DoesNotExist:
            return {'is_member': False}


class CommunityMembershipSerializer(serializers.ModelSerializer):
    """Сериализатор для членства в сообществе"""
    user = UserShortSerializer(read_only=True)
    community = CommunitySerializer(read_only=True)
    
    class Meta:
        model = CommunityMembership
        fields = ['id', 'user', 'community', 'role', 'joined_at']


class CommunityChatSerializer(serializers.ModelSerializer):
    """Сериализатор для чатов сообщества"""
    community = CommunitySerializer(read_only=True)
    
    class Meta:
        model = CommunityChat
        fields = ['id', 'community', 'name', 'description']
