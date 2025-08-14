"""
Middleware для изоляции данных агентств
"""
from django.http import Http404
from django.core.exceptions import PermissionDenied


class AgencyMiddleware:
    """
    Middleware для автоматической фильтрации данных по агентству текущего пользователя
    """
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Добавляем информацию об агентстве к запросу
        if hasattr(request, 'user') and request.user.is_authenticated:
            if hasattr(request.user, 'agency'):
                request.agency = request.user.agency
            else:
                # Суперадмин Circle может работать со всеми агентствами
                request.agency = None
        else:
            request.agency = None

        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        """
        Обработка представлений для проверки доступа к агентству
        """
        # Если в URL есть agency_id, проверяем права доступа
        if 'agency_id' in view_kwargs:
            agency_id = view_kwargs['agency_id']
            
            if request.user.is_authenticated:
                # Суперадмин может доступ ко всем агентствам
                if request.user.is_superuser:
                    return None
                
                # Обычные пользователи могут работать только со своим агентством
                if hasattr(request.user, 'agency') and request.user.agency:
                    if str(request.user.agency.id) != str(agency_id):
                        raise PermissionDenied("Доступ запрещен к данному агентству")
                else:
                    raise PermissionDenied("Пользователь не привязан к агентству")
            else:
                raise PermissionDenied("Требуется авторизация")

        return None


def get_agency_filter(request):
    """
    Помощник для получения фильтра по агентству
    """
    if hasattr(request, 'agency') and request.agency:
        return {'agency': request.agency}
    return {}


def check_agency_permission(request, obj):
    """
    Проверяет, имеет ли пользователь доступ к объекту агентства
    """
    if request.user.is_superuser:
        return True
    
    if hasattr(request, 'agency') and request.agency:
        if hasattr(obj, 'agency'):
            return obj.agency == request.agency
        elif hasattr(obj, 'agency_id'):
            return obj.agency_id == request.agency.id
    
    return False