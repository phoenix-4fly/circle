# API views для пользователей Agency Platform
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login
from django_filters.rest_framework import DjangoFilterBackend

from .models import User, AgencyUserProfile, AgencyClient
from .serializers import LoginSerializer, UserSerializer, AgencyUserProfileSerializer, AgencyClientSerializer


class AuthViewSet(viewsets.GenericViewSet):
    """Аутентификация для Agency Platform"""
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        """Вход в Agency Platform"""
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Создаем JWT токены
            refresh = RefreshToken.for_user(user)
            
            # Обновляем последнюю активность
            user.agency_profile.update_last_activity()
            
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserSerializer(user).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def logout(self, request):
        """Выход из Agency Platform"""
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({'message': 'Выход выполнен успешно'})
        except Exception as e:
            return Response({'error': 'Ошибка при выходе'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Информация о текущем пользователе"""
        return Response(UserSerializer(request.user).data)


class AgencyUserViewSet(viewsets.ModelViewSet):
    """Управление пользователями агентства"""
    serializer_class = AgencyUserProfileSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['role', 'is_active']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'position']

    def get_queryset(self):
        """Показываем только пользователей своего агентства"""
        user = self.request.user
        try:
            agency = user.agency_profile.agency
            return AgencyUserProfile.objects.filter(agency=agency)
        except AgencyUserProfile.DoesNotExist:
            return AgencyUserProfile.objects.none()

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Активировать пользователя"""
        profile = self.get_object()
        profile.is_active = True
        profile.save()
        return Response({'status': 'activated'})

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Деактивировать пользователя"""
        profile = self.get_object()
        profile.is_active = False
        profile.save()
        return Response({'status': 'deactivated'})


class AgencyClientViewSet(viewsets.ModelViewSet):
    """Управление клиентами агентства"""
    serializer_class = AgencyClientSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['segment', 'gender', 'is_active', 'city']
    search_fields = ['first_name', 'last_name', 'phone', 'email']
    ordering_fields = ['created_at', 'last_contact_date', 'total_spent']
    ordering = ['-created_at']

    def get_queryset(self):
        """Показываем только клиентов своего агентства"""
        user = self.request.user
        try:
            agency = user.agency_profile.agency
            return AgencyClient.objects.filter(agency=agency)
        except AgencyUserProfile.DoesNotExist:
            return AgencyClient.objects.none()

    def perform_create(self, serializer):
        """При создании клиента привязываем к агентству пользователя"""
        user = self.request.user
        agency = user.agency_profile.agency
        serializer.save(agency=agency, created_by=user)

    @action(detail=False, methods=['get'])
    def search_by_phone(self, request):
        """Поиск клиента по телефону"""
        phone = request.query_params.get('phone')
        if not phone:
            return Response({'error': 'Параметр phone обязателен'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            agency = request.user.agency_profile.agency
            client = AgencyClient.objects.get(agency=agency, phone=phone)
            return Response(AgencyClientSerializer(client).data)
        except AgencyClient.DoesNotExist:
            return Response({'error': 'Клиент не найден'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def update_contact_date(self, request, pk=None):
        """Обновить дату последнего контакта"""
        client = self.get_object()
        from django.utils import timezone
        client.last_contact_date = timezone.now()
        client.save()
        return Response({'status': 'contact date updated'})