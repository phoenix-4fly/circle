from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from decimal import Decimal

from .models import (
    Booking, BookingSource, BookingParticipant,
    BookingReservation, ExternalBookingRequest, CircleRequest,
    CommonClient, PhoneBlacklist, BookingRateLimit
)
from .serializers import (
    BookingDetailSerializer, CreateBookingSerializer, ApproveBookingSerializer,
    RejectBookingSerializer, BookingSourceSerializer, BookingParticipantSerializer,
    CreateBookingWithParticipantsSerializer, BookingReservationSerializer,
    ExternalBookingRequestSerializer, CircleRequestSerializer,
    EnhancedBookingDetailSerializer
)
from apps.tours.models import TourSession


########################################
# Permission для менеджеров
########################################
class IsManagerPermission(permissions.BasePermission):
    """
    Доступ только для сотрудников/менеджеров (связанных с агентством)
    """
    message = "У вас нет прав для выполнения этого действия."

    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_staff or request.user.is_superuser
        )


########################################
# Основной ViewSet
########################################
class BookingViewSet(viewsets.ModelViewSet):
    """
    /api/bookings/

    - POST /  → пользователь оставляет заявку
    - GET /my/ → пользователь видит свои заявки
    - GET /pending/ → менеджер видит заявки на подтверждение
    - PATCH /{id}/approve/ → менеджер подтверждает
    - PATCH /{id}/reject/ → менеджер отклоняет
    """
    queryset = Booking.objects.select_related(
        'user', 'session', 'session__tour', 'approved_by'
    ).order_by('-created_at')
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateBookingSerializer
        elif self.action == 'create_with_participants':
            return CreateBookingWithParticipantsSerializer
        elif self.action == 'approve':
            return ApproveBookingSerializer
        elif self.action == 'reject':
            return RejectBookingSerializer
        elif self.action in ['retrieve', 'list']:
            return EnhancedBookingDetailSerializer
        return BookingDetailSerializer

    def get_queryset(self):
        user = self.request.user
        qs = self.queryset

        if user.is_superuser:
            return qs

        if user.is_staff and hasattr(user, 'agency') and user.agency:
            # Менеджеры турагентства видят только свои туры
            return qs.filter(session__tour__agency=user.agency)

        # Обычный пользователь видит только свои бронирования
        return qs.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    #################################
    # Пользовательское: мои заявки
    #################################
    @action(detail=False, methods=['get'])
    def my(self, request):
        """
        /api/bookings/my/
        - Список только своих заявок
        """
        qs = self.get_queryset().filter(user=request.user)
        page = self.paginate_queryset(qs)
        serializer = BookingDetailSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    #################################
    # Для менеджеров: pending заявки
    #################################
    @action(
        detail=False,
        methods=['get'],
        permission_classes=[IsManagerPermission]
    )
    def pending(self, request):
        """
        /api/bookings/pending/
        - Все заявки со статусом 'requested'
        - Только для менеджеров
        """
        qs = self.get_queryset().filter(status='requested')
        page = self.paginate_queryset(qs)
        serializer = BookingDetailSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    #################################
    # Менеджер подтверждает заявку
    #################################
    @action(
        detail=True,
        methods=['patch'],
        permission_classes=[IsManagerPermission]
    )
    def approve(self, request, pk=None):
        """
        /api/bookings/{id}/approve/
        - Менеджер подтверждает заявку
        """
        booking = self.get_object()

        serializer = ApproveBookingSerializer(booking, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(approved_by=request.user)

        return Response(
            {"status": "approved", "message": "Бронирование успешно подтверждено."},
            status=status.HTTP_200_OK
        )

    #################################
    # Менеджер отклоняет заявку
    #################################
    @action(
        detail=True,
        methods=['patch'],
        permission_classes=[IsManagerPermission]
    )
    def reject(self, request, pk=None):
        """
        /api/bookings/{id}/reject/
        - Менеджер отклоняет заявку
        - Требует поле cancel_reason
        """
        booking = self.get_object()

        serializer = RejectBookingSerializer(booking, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(approved_by=request.user)

        return Response(
            {"status": "cancelled", "message": "Заявка была отклонена."},
            status=status.HTTP_200_OK
        )
    
    #################################
    # Создание бронирования с участниками
    #################################
    @action(detail=False, methods=['post'])
    def create_with_participants(self, request):
        """
        /api/bookings/create_with_participants/
        - Создание бронирования с детализированным списком участников
        - Проверка лимитов и ограничений
        """
        # Проверяем лимит бронирований (3 в час)
        if not check_booking_rate_limit(request.user):
            return Response(
                {"error": "Превышен лимит бронирований. Можно создавать не более 3 бронирований в час."},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        # Проверяем количество участников (макс 10)
        participants = request.data.get('participants', [])
        if len(participants) > 10:
            return Response(
                {"error": "Максимальное количество участников: 10"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = CreateBookingWithParticipantsSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()

        # Возвращаем детализированную информацию о бронировании
        response_serializer = EnhancedBookingDetailSerializer(booking)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    #################################
    # Проверка доступности сессии
    #################################
    @action(detail=False, methods=['get'])
    def check_availability(self, request):
        """
        /api/bookings/check_availability/?session_id=X&seats=Y
        - Проверка доступности мест для бронирования
        """
        session_id = request.query_params.get('session_id')
        seats = int(request.query_params.get('seats', 1))
        
        try:
            session = TourSession.objects.get(id=session_id)
        except TourSession.DoesNotExist:
            return Response(
                {"error": "Сессия тура не найдена"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Проверяем доступность
        available = session.available_seats >= seats
        
        return Response({
            "session_id": session_id,
            "requested_seats": seats,
            "available_seats": session.available_seats,
            "is_available": available,
            "price_per_person": session.get_effective_price(),
            "total_price": session.get_effective_price() * seats,
            "child_price": session.get_effective_price() * Decimal('0.9'),  # 10% скидка
            "session_date": session.date_start,
            "booking_deadline": session.date_start - timezone.timedelta(hours=6)
        })
    
    #################################
    # Расчет детализированной цены
    #################################
    @action(detail=False, methods=['post'])
    def calculate_price(self, request):
        """
        /api/bookings/calculate_price/
        - Расчет детализированной цены для участников
        """
        session_id = request.data.get('session_id')
        participants = request.data.get('participants', [])
        promo_code = request.data.get('promo_code')
        bonus_used = Decimal(str(request.data.get('bonus_used', 0)))
        
        try:
            session = TourSession.objects.get(id=session_id)
        except TourSession.DoesNotExist:
            return Response(
                {"error": "Сессия тура не найдена"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not participants:
            return Response(
                {"error": "Список участников не может быть пустым"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Расчет цены по участникам
        base_price = session.get_effective_price()
        breakdown = {
            "session_id": session_id,
            "base_price_per_person": base_price,
            "participants": [],
            "summary": {
                "adults": 0,
                "children": 0,
                "total_adult_price": Decimal('0'),
                "total_child_price": Decimal('0'),
                "subtotal": Decimal('0'),
                "total_discount": Decimal('0'),
                "bonus_used": bonus_used,
                "final_total": Decimal('0')
            }
        }
        
        for participant in participants:
            birth_year = participant.get('birth_year')
            if not birth_year:
                continue
                
            age = timezone.now().year - birth_year
            is_child = age < 5
            individual_price = base_price if not is_child else base_price * Decimal('0.9')
            discount = Decimal('10') if is_child else Decimal('0')
            
            participant_data = {
                "name": f"{participant.get('first_name', '')} {participant.get('last_name', '')}",
                "age": age,
                "type": "child" if is_child else "adult",
                "base_price": base_price,
                "discount_percent": discount,
                "individual_price": individual_price
            }
            
            breakdown["participants"].append(participant_data)
            
            if is_child:
                breakdown["summary"]["children"] += 1
                breakdown["summary"]["total_child_price"] += individual_price
            else:
                breakdown["summary"]["adults"] += 1
                breakdown["summary"]["total_adult_price"] += individual_price
        
        # Общий расчет
        summary = breakdown["summary"]
        summary["subtotal"] = summary["total_adult_price"] + summary["total_child_price"]
        summary["child_discount_amount"] = summary["children"] * base_price * Decimal('0.1')
        
        # Применяем бонусы
        final_total = summary["subtotal"] - bonus_used
        summary["final_total"] = max(final_total, Decimal('0'))
        
        return Response(breakdown)


########################################
# BookingReservation ViewSet
########################################
class BookingReservationViewSet(viewsets.ModelViewSet):
    """
    API для управления временными резервациями мест
    /api/reservations/
    """
    queryset = BookingReservation.objects.select_related(
        'session', 'reserved_by_user', 'reserved_by_source'
    ).order_by('-reserved_at')
    serializer_class = BookingReservationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return self.queryset
        
        # Обычные пользователи видят только свои резервации
        return self.queryset.filter(reserved_by_user=user)
    
    def perform_create(self, serializer):
        """Автоматически привязываем к текущему пользователю"""
        serializer.save(reserved_by_user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def convert_to_booking(self, request, pk=None):
        """
        /api/reservations/{id}/convert_to_booking/
        - Конвертация резервации в полноценное бронирование
        """
        reservation = self.get_object()
        
        if reservation.is_expired:
            return Response(
                {"error": "Резервация истекла"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if reservation.is_converted:
            return Response(
                {"error": "Резервация уже конвертирована"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Создаем бронирование на основе резервации
        booking = Booking.objects.create(
            user=reservation.reserved_by_user,
            session=reservation.session,
            tour=reservation.session.tour,
            seats_reserved=reservation.seats_count,
            status='pending'
        )
        
        # Привязываем резервацию к бронированию
        reservation.converted_to_booking = booking
        reservation.save()
        
        response_serializer = EnhancedBookingDetailSerializer(booking)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def cleanup_expired(self, request):
        """
        /api/reservations/cleanup_expired/
        - Очистка истекших резерваций (только для администраторов)
        """
        if not request.user.is_staff:
            return Response(
                {"error": "Недостаточно прав"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        cleaned_count = BookingReservation.cleanup_expired()
        return Response({
            "message": f"Очищено {cleaned_count} истекших резерваций"
        })


########################################
# CircleRequest ViewSet
########################################
class CircleRequestViewSet(viewsets.ModelViewSet):
    """
    API для заявок из Circle App
    /api/circle-requests/
    """
    queryset = CircleRequest.objects.select_related(
        'agency', 'circle_user', 'session', 'tour', 'handled_by'
    ).order_by('-created_at')
    serializer_class = CircleRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_superuser:
            return self.queryset
        
        # Менеджеры видят заявки для своих агентств
        if hasattr(user, 'agency_profile') and user.agency_profile:
            return self.queryset.filter(agency=user.agency_profile.agency)
        
        # Обычные пользователи видят свои заявки
        return self.queryset.filter(circle_user=user)
    
    @action(detail=True, methods=['patch'], permission_classes=[IsManagerPermission])
    def handle_request(self, request, pk=None):
        """
        /api/circle-requests/{id}/handle_request/
        - Обработка заявки менеджером (принять/отклонить)
        """
        circle_request = self.get_object()
        action_type = request.data.get('action')  # 'approve' или 'reject'
        response_message = request.data.get('response_message', '')
        
        if circle_request.status != 'pending':
            return Response(
                {"error": "Заявка уже обработана"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if action_type == 'approve':
            # Создаем бронирование
            booking = Booking.objects.create(
                user=circle_request.circle_user,
                session=circle_request.session,
                tour=circle_request.tour,
                seats_reserved=circle_request.participants_count,
                status='approved',
                approved_by=request.user,
                approved_at=timezone.now(),
                expires_at=timezone.now() + timezone.timedelta(hours=1)
            )
            
            circle_request.created_booking = booking
            circle_request.status = 'approved'
            
        elif action_type == 'reject':
            circle_request.status = 'rejected'
        else:
            return Response(
                {"error": "Неверное действие. Используйте 'approve' или 'reject'"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        circle_request.handled_by = request.user
        circle_request.handled_at = timezone.now()
        circle_request.response_message = response_message
        circle_request.save()
        
        return Response({
            "status": circle_request.status,
            "message": f"Заявка {circle_request.status}",
            "booking_id": circle_request.created_booking.id if circle_request.created_booking else None
        })


########################################
# ExternalBookingRequest ViewSet (Admin Only)
########################################
class ExternalBookingRequestViewSet(viewsets.ModelViewSet):
    """
    API для внешних заявок на бронирование (только для администраторов)
    /api/external-requests/
    """
    queryset = ExternalBookingRequest.objects.select_related(
        'source', 'tour_session', 'created_booking'
    ).order_by('-created_at')
    serializer_class = ExternalBookingRequestSerializer
    permission_classes = [permissions.IsAdminUser]
    
    @action(detail=True, methods=['post'])
    def process_request(self, request, pk=None):
        """
        /api/external-requests/{id}/process_request/
        - Обработка внешней заявки
        """
        external_request = self.get_object()
        
        if external_request.status != 'pending':
            return Response(
                {"error": "Заявка уже обработана"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Логика обработки внешней заявки
            external_request.status = 'processing'
            external_request.save()
            
            # Здесь будет логика создания бронирования
            # На основе external_request.participants_data
            
            return Response({
                "status": "processing",
                "message": "Заявка взята в обработку"
            })
            
        except Exception as e:
            external_request.status = 'error'
            external_request.error_message = str(e)
            external_request.save()
            
            return Response(
                {"error": "Ошибка обработки заявки", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


########################################
# CommonClient ViewSet для поиска клиентов
########################################
class CommonClientViewSet(viewsets.ModelViewSet):
    """
    API для работы с общей базой клиентов
    /api/common-clients/
    """
    queryset = CommonClient.objects.all().order_by('-created_at')
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        # Добавим сериализатор позже
        return None

    @action(detail=False, methods=['get'], permission_classes=[])
    def find_by_phone(self, request):
        """
        Поиск клиента по номеру телефона для автозаполнения
        GET /api/common-clients/find_by_phone/?phone=+998901234567
        """
        phone = request.query_params.get('phone')
        if not phone:
            return Response(
                {'error': 'Параметр phone обязателен'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Очищаем номер телефона
        import re
        clean_phone = re.sub(r'[^\d+]', '', phone)

        # Проверяем черный список
        if PhoneBlacklist.is_blacklisted(clean_phone):
            return Response(
                {'error': 'Номер заблокирован', 'blacklisted': True},
                status=status.HTTP_403_FORBIDDEN
            )

        # Ищем клиента
        client = CommonClient.find_by_phone(clean_phone)
        if client:
            return Response(client.get_suggested_data())
        
        return Response({'found': False})

    @action(detail=False, methods=['post'])
    def create_or_update(self, request):
        """
        Создание или обновление клиента в общей базе
        POST /api/common-clients/create_or_update/
        """
        phone = request.data.get('phone_number')
        if not phone:
            return Response(
                {'error': 'phone_number обязателен'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Очищаем номер
        import re
        clean_phone = re.sub(r'[^\d+]', '', phone)

        # Проверяем черный список
        if PhoneBlacklist.is_blacklisted(clean_phone):
            return Response(
                {'error': 'Номер заблокирован'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Определяем источник
        source = 'circle' if hasattr(request.user, 'telegram_id') else 'agency'

        # Создаем или обновляем клиента
        client, created = CommonClient.objects.get_or_create(
            phone_number=clean_phone,
            defaults={
                'first_name': request.data.get('first_name', ''),
                'last_name': request.data.get('last_name', ''),
                'birth_year': int(request.data.get('birth_year', 2000)),
                'source': source,
                'circle_user': request.user if source == 'circle' else None,
            }
        )

        if not created:
            # Обновляем существующего клиента
            client.first_name = request.data.get('first_name', client.first_name)
            client.last_name = request.data.get('last_name', client.last_name)
            client.birth_year = int(request.data.get('birth_year', client.birth_year))
            client.save()

        return Response({
            'created': created,
            'client': client.get_suggested_data()
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


########################################
# Rate Limiting Middleware для BookingViewSet
########################################
def check_booking_rate_limit(user):
    """Проверка и обновление лимитов бронирования"""
    if not BookingRateLimit.can_book(user):
        return False
    BookingRateLimit.record_booking(user)
    return True