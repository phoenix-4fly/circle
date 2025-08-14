from rest_framework import viewsets, permissions
from .models import TravelAgency
from .serializers import TravelAgencySerializer


class IsAdminOrStaff(permissions.BasePermission):
    """
    Разрешение только для сотрудников и админов
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            request.user.is_staff or request.user.is_superuser
        )


class TravelAgencyViewSet(viewsets.ModelViewSet):
    """
    /api/agencies/
    - GET (list/detail): публичный доступ для всех (нужно для отображения логотипов)
    - POST/PUT/PATCH/DELETE: только для admin и staff
    """
    queryset = TravelAgency.objects.filter(is_active=True).order_by('name')
    serializer_class = TravelAgencySerializer

    def get_permissions(self):
        """
        Публичный доступ для чтения, ограниченный для изменений
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        else:
            permission_classes = [IsAdminOrStaff]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        """
        Для публичного доступа - все активные агентства
        Для админов/менеджеров - фильтрация по правам
        """
        qs = self.queryset
        user = self.request.user

        # Публичный доступ для чтения
        if self.action in ['list', 'retrieve']:
            return qs

        # Авторизованный доступ для изменений
        if not user.is_authenticated:
            return qs.none()

        if user.is_superuser:
            return TravelAgency.objects.all().order_by('name')

        if user.is_staff and hasattr(user, 'agency'):
            # Менеджер агентства видит только своё агентство
            return TravelAgency.objects.filter(id=user.agency.id)

        return qs.none()