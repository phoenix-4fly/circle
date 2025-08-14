# API views для Agency Platform
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import TravelAgency
from .serializers import TravelAgencySerializer, TravelAgencyListSerializer


class TravelAgencyViewSet(viewsets.ModelViewSet):
    """
    API для управления агентствами в Agency Platform
    """
    queryset = TravelAgency.objects.all()
    serializer_class = TravelAgencySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'is_verified', 'subscription_plan', 'city']
    search_fields = ['name', 'legal_name', 'email', 'tax_number']
    ordering_fields = ['name', 'created_at', 'average_rating', 'total_tours']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """Используем упрощенный сериализатор для списка"""
        if self.action == 'list':
            return TravelAgencyListSerializer
        return TravelAgencySerializer

    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Получить статистику агентства"""
        agency = self.get_object()
        stats = {
            'total_tours': agency.total_tours,
            'total_clients': agency.total_clients,
            'total_sales': float(agency.total_sales),
            'average_rating': float(agency.average_rating),
            'total_reviews': agency.total_reviews,
        }
        return Response(stats)

    @action(detail=True, methods=['post'])
    def update_statistics(self, request, pk=None):
        """Обновить статистику агентства"""
        agency = self.get_object()
        # Здесь можно добавить логику пересчета статистики
        # agency.update_statistics()
        return Response({'status': 'statistics updated'})

    @action(detail=False, methods=['get'])
    def my_agency(self, request):
        """Получить агентство текущего пользователя"""
        user = request.user
        try:
            agency_profile = user.agency_profile
            agency = agency_profile.agency
            serializer = self.get_serializer(agency)
            return Response(serializer.data)
        except AttributeError:
            return Response(
                {'error': 'User is not associated with any agency'}, 
                status=status.HTTP_404_NOT_FOUND
            )