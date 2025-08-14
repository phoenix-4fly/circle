from rest_framework import serializers
from django.utils import timezone
from decimal import Decimal

from apps.bookings.models import (
    Booking, BookingSource, BookingParticipant, 
    BookingReservation, ExternalBookingRequest, CircleRequest
)
from apps.tours.models import TourSession, PromoCode
from apps.users.models import User
from apps.referrals.models import ReferralPartner
from apps.tours.serializers import PromotionSerializer, PromoCodeSerializer


############################################
# Simple User Serializer
############################################
class BookingUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']


############################################
# Session Serializer with Discounts
############################################
class BookingSessionSerializer(serializers.ModelSerializer):
    tour_title = serializers.CharField(source='tour.title', read_only=True)
    promotions = PromotionSerializer(many=True, read_only=True)
    promo_codes = PromoCodeSerializer(many=True, read_only=True)

    class Meta:
        model = TourSession
        fields = [
            'id',
            'tour_title',
            'date_start',
            'date_end',
            'price',
            'promotions',
            'promo_codes'
        ]


############################################
# Booking Detail Serializer
############################################
class BookingDetailSerializer(serializers.ModelSerializer):
    user = BookingUserSerializer(read_only=True)
    session = BookingSessionSerializer(read_only=True)
    approved_by = BookingUserSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id',
            'user',
            'session',
            'promo_code',
            'seats_reserved',
            'selected_transport',
            'selected_accommodation',
            'base_price',
            'discount_amount',
            'bonus_used_amount',
            'final_price_paid',
            'referral_partner',
            'status',
            'approved_by',
            'approved_at',
            'expires_at',
            'cancel_reason',
            'comment',
            'created_at'
        ]


############################################
# Create Booking Serializer
############################################
class CreateBookingSerializer(serializers.ModelSerializer):
    promo_code = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    bonus_used_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )

    class Meta:
        model = Booking
        fields = [
            'session',
            'seats_reserved',
            'selected_transport',
            'selected_accommodation',
            'comment',
            'promo_code',
            'bonus_used_amount'
        ]

    def validate(self, data):
        session = data.get('session')
        seats = data.get('seats_reserved', 1)

        if not session.is_active:
            raise serializers.ValidationError("Выбранная дата тура недоступна для бронирования.")

        if session.available_seats < seats:
            raise serializers.ValidationError(
                f"На выбранную дату осталось только {session.available_seats} мест."
            )

        return data

    def create(self, validated_data):
        request = self.context['request']
        user = request.user
        session = validated_data['session']
        seats = validated_data.get('seats_reserved', 1)
        promo_code_str = validated_data.get('promo_code')
        bonus_used = validated_data.get('bonus_used_amount', Decimal('0.00'))

        # 1️⃣ Базовая цена
        base_price = session.price * seats
        total_discount = Decimal('0.00')
        applied_promo = None

        # 2️⃣ Применяем промокод
        if promo_code_str:
            try:
                promo = PromoCode.objects.get(code=promo_code_str, session=session)
                if promo.is_currently_valid() and promo.can_use():
                    discount = promo.calculate_discount(base_price)
                    total_discount += discount
                    applied_promo = promo
                else:
                    raise serializers.ValidationError("Промокод недействителен или превышен лимит использования.")
            except PromoCode.DoesNotExist:
                raise serializers.ValidationError("Промокод не найден.")

        # 3️⃣ Применяем активные акции
        for promo in session.promotions.filter(is_active=True):
            if promo.is_currently_valid():
                total_discount += promo.calculate_discount(base_price)

        # 4️⃣ Проверка и применение бонусов пользователя
        if bonus_used > user.bonus_balance:
            raise serializers.ValidationError("Недостаточно бонусов на счёте.")
        if bonus_used > (base_price - total_discount):
            bonus_used = base_price - total_discount

        # 5️⃣ Финальная сумма
        final_price = base_price - total_discount - bonus_used
        if final_price < 0:
            final_price = Decimal('0.00')

        # 6️⃣ Учитываем рефералку (только если это первый платный заказ)
        referral_partner = None
        if user.is_first_booking():
            referral_partner = user.invited_by

        # 7️⃣ Создаём бронь
        booking = Booking.objects.create(
            user=user,
            session=session,
            tour=session.tour,
            seats_reserved=seats,
            base_price=base_price,
            discount_amount=total_discount,
            bonus_used_amount=bonus_used,
            final_price_paid=final_price,
            promo_code=applied_promo,
            referral_partner=referral_partner,
            selected_transport=validated_data.get('selected_transport', ''),
            selected_accommodation=validated_data.get('selected_accommodation', ''),
            comment=validated_data.get('comment', ''),
            status='requested'
        )

        # 8️⃣ Списание бонусов у пользователя
        if bonus_used > 0:
            user.bonus_balance -= bonus_used
            user.save()

        # 9️⃣ Промокод — увеличение счетчика использования
        if applied_promo:
            applied_promo.used_count += 1
            applied_promo.save()

        return booking


############################################
# Approve Booking Serializer
############################################
class ApproveBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['id']

    def validate(self, data):
        booking = self.instance
        if booking.status != 'requested':
            raise serializers.ValidationError("Эта заявка уже обработана.")
        if booking.session.available_seats < booking.seats_reserved:
            raise serializers.ValidationError(
                f"Недостаточно мест. Осталось {booking.session.available_seats}."
            )
        return data

    def save(self, approved_by):
        booking = self.instance
        booking.status = 'approved'
        booking.approved_by = approved_by
        booking.approved_at = timezone.now()
        booking.expires_at = timezone.now() + timezone.timedelta(minutes=60)
        booking.save()
        return booking


############################################
# Reject Booking Serializer
############################################
class RejectBookingSerializer(serializers.ModelSerializer):
    cancel_reason = serializers.CharField()

    class Meta:
        model = Booking
        fields = ['id', 'cancel_reason']

    def validate(self, data):
        booking = self.instance
        if booking.status != 'requested':
            raise serializers.ValidationError("Эта заявка уже обработана.")
        return data

    def save(self, approved_by):
        booking = self.instance
        booking.status = 'cancelled'
        booking.approved_by = approved_by
        booking.approved_at = timezone.now()
        booking.cancel_reason = self.validated_data.get('cancel_reason')
        booking.save()
        return booking


############################################
# NEW MODELS SERIALIZERS
############################################

############################################
# BookingSource Serializer
############################################
class BookingSourceSerializer(serializers.ModelSerializer):
    """Сериализатор для источников бронирования"""
    
    class Meta:
        model = BookingSource
        fields = [
            'id', 'name', 'source_type', 'is_active', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


############################################
# BookingParticipant Serializer
############################################
class BookingParticipantSerializer(serializers.ModelSerializer):
    """Сериализатор для участников бронирования с автоматическим расчетом скидок"""
    
    current_age = serializers.IntegerField(read_only=True)
    full_name = serializers.CharField(read_only=True)
    
    class Meta:
        model = BookingParticipant
        fields = [
            'id', 'first_name', 'last_name', 'phone_number', 'birth_year',
            'participant_type', 'age_at_booking', 'individual_price', 
            'discount_applied', 'discount_amount', 'current_age', 'full_name',
            'created_at'
        ]
        read_only_fields = [
            'id', 'participant_type', 'age_at_booking', 'individual_price',
            'discount_applied', 'discount_amount', 'current_age', 'full_name',
            'created_at'
        ]
    
    def validate_birth_year(self, value):
        """Валидация года рождения"""
        current_year = timezone.now().year
        if value > current_year:
            raise serializers.ValidationError("Год рождения не может быть в будущем")
        if value < 1900:
            raise serializers.ValidationError("Год рождения слишком давний")
        return value


############################################
# Create Booking with Participants Serializer
############################################
class CreateBookingWithParticipantsSerializer(serializers.ModelSerializer):
    """Расширенный сериализатор для создания бронирования с участниками"""
    
    participants = BookingParticipantSerializer(many=True, write_only=True)
    promo_code = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    bonus_used_amount = serializers.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal('0.00')
    )
    
    class Meta:
        model = Booking
        fields = [
            'session', 'participants', 'selected_transport', 
            'selected_accommodation', 'comment', 'promo_code', 
            'bonus_used_amount'
        ]
    
    def validate_participants(self, value):
        """Валидация списка участников"""
        if not value:
            raise serializers.ValidationError("Необходимо указать хотя бы одного участника")
        if len(value) > 10:
            raise serializers.ValidationError("Максимум 10 участников на одно бронирование")
        return value
    
    def validate(self, data):
        """Общая валидация бронирования"""
        session = data.get('session')
        participants = data.get('participants', [])
        
        if not session.is_active:
            raise serializers.ValidationError("Выбранная дата тура недоступна для бронирования")
        
        # Проверяем доступность мест
        total_seats = len(participants)
        if session.available_seats < total_seats:
            raise serializers.ValidationError(
                f"На выбранную дату осталось только {session.available_seats} мест"
            )
        
        return data
    
    def create(self, validated_data):
        """Создание бронирования с участниками и автоматическим расчетом цен"""
        participants_data = validated_data.pop('participants')
        request = self.context['request']
        user = request.user
        session = validated_data['session']
        
        # Создаем основное бронирование
        booking = Booking.objects.create(
            user=user,
            session=session,
            tour=session.tour,
            seats_reserved=len(participants_data),
            selected_transport=validated_data.get('selected_transport', ''),
            selected_accommodation=validated_data.get('selected_accommodation', ''),
            comment=validated_data.get('comment', ''),
            status='pending',
            # Детальные цены будут рассчитаны в calculate_final_price
            adult_count=0,
            child_count=0,
            total_adult_price=Decimal('0'),
            total_child_price=Decimal('0'),
            total_discount_amount=Decimal('0')
        )
        
        # Создаем участников
        for participant_data in participants_data:
            BookingParticipant.objects.create(
                booking=booking,
                **participant_data
            )
        
        # Применяем промокод если есть
        promo_code_str = validated_data.get('promo_code')
        if promo_code_str:
            try:
                promo = PromoCode.objects.get(code=promo_code_str, session=session)
                if promo.is_currently_valid() and promo.can_use():
                    booking.promo_code = promo
                    promo.used_count += 1
                    promo.save()
                else:
                    raise serializers.ValidationError("Промокод недействителен")
            except PromoCode.DoesNotExist:
                raise serializers.ValidationError("Промокод не найден")
        
        # Применяем бонусы
        bonus_used = validated_data.get('bonus_used_amount', Decimal('0'))
        if bonus_used > 0:
            if bonus_used > user.bonus_balance:
                raise serializers.ValidationError("Недостаточно бонусов на счёте")
            booking.bonus_used_amount = bonus_used
            user.bonus_balance -= bonus_used
            user.save()
        
        # Финальный расчет цены с учетом детских скидок
        booking.calculate_final_price()
        booking.save()
        
        return booking


############################################
# BookingReservation Serializer
############################################
class BookingReservationSerializer(serializers.ModelSerializer):
    """Сериализатор для временных резерваций мест"""
    
    is_expired = serializers.BooleanField(read_only=True)
    is_converted = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = BookingReservation
        fields = [
            'id', 'session', 'seats_count', 'reserved_by_user', 
            'reserved_by_source', 'external_reference', 'reserved_at',
            'expires_at', 'converted_to_booking', 'is_expired', 'is_converted'
        ]
        read_only_fields = [
            'id', 'reserved_at', 'converted_to_booking', 
            'is_expired', 'is_converted'
        ]
    
    def validate(self, data):
        """Валидация резервации"""
        session = data.get('session')
        seats = data.get('seats_count')
        
        if seats <= 0:
            raise serializers.ValidationError("Количество мест должно быть больше 0")
        
        if session.available_seats < seats:
            raise serializers.ValidationError(
                f"Недостаточно мест для резервации. Доступно: {session.available_seats}"
            )
        
        # Проверяем что указан либо пользователь, либо источник
        user = data.get('reserved_by_user')
        source = data.get('reserved_by_source')
        
        if not user and not source:
            raise serializers.ValidationError(
                "Необходимо указать либо пользователя, либо источник резервации"
            )
        
        if user and source:
            raise serializers.ValidationError(
                "Нельзя указывать одновременно пользователя и источник"
            )
        
        return data
    
    def create(self, validated_data):
        """Создание резервации с автоматическим временем истечения"""
        if not validated_data.get('expires_at'):
            # По умолчанию резервация на 15 минут
            validated_data['expires_at'] = timezone.now() + timezone.timedelta(minutes=15)
        
        return super().create(validated_data)


############################################
# ExternalBookingRequest Serializer
############################################
class ExternalBookingRequestSerializer(serializers.ModelSerializer):
    """Сериализатор для внешних заявок на бронирование"""
    
    class Meta:
        model = ExternalBookingRequest
        fields = [
            'id', 'source', 'external_id', 'request_data', 
            'tour_session', 'participants_data', 'status',
            'error_message', 'processed_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'processed_at', 'created_at', 'updated_at'
        ]
    
    def validate_participants_data(self, value):
        """Валидация данных участников"""
        if not isinstance(value, list) or not value:
            raise serializers.ValidationError("participants_data должен содержать список участников")
        
        for i, participant in enumerate(value):
            if not isinstance(participant, dict):
                raise serializers.ValidationError(f"Участник {i+1} должен быть объектом")
            
            required_fields = ['first_name', 'last_name', 'birth_year']
            for field in required_fields:
                if field not in participant:
                    raise serializers.ValidationError(f"Участник {i+1}: отсутствует поле {field}")
        
        return value


############################################
# CircleRequest Serializer
############################################
class CircleRequestSerializer(serializers.ModelSerializer):
    """Сериализатор для заявок из Circle App"""
    
    class Meta:
        model = CircleRequest
        fields = [
            'id', 'agency', 'circle_user', 'session', 'tour',
            'participants_count', 'special_requirements', 'status',
            'response_message', 'created_at', 'handled_at', 
            'expires_at', 'handled_by'
        ]
        read_only_fields = [
            'id', 'created_at', 'handled_at', 'expires_at', 'handled_by'
        ]
    
    def validate_participants_count(self, value):
        """Валидация количества участников"""
        if value <= 0:
            raise serializers.ValidationError("Количество участников должно быть больше 0")
        if value > 10:
            raise serializers.ValidationError("Максимум 10 участников на заявку")
        return value
    
    def create(self, validated_data):
        """Создание заявки с автоматическим временем истечения"""
        if not validated_data.get('expires_at'):
            # По умолчанию заявка истекает через 30 минут
            validated_data['expires_at'] = timezone.now() + timezone.timedelta(minutes=30)
        
        validated_data['status'] = 'pending'
        return super().create(validated_data)


############################################
# Enhanced Booking Detail Serializer
############################################
class EnhancedBookingDetailSerializer(serializers.ModelSerializer):
    """Расширенный сериализатор с детализацией участников и цен"""
    
    user = BookingUserSerializer(read_only=True)
    session = BookingSessionSerializer(read_only=True)
    approved_by = BookingUserSerializer(read_only=True)
    participants = BookingParticipantSerializer(many=True, read_only=True)
    booking_source = BookingSourceSerializer(read_only=True)
    pricing_breakdown = serializers.SerializerMethodField()
    
    class Meta:
        model = Booking
        fields = [
            'id', 'user', 'session', 'participants', 'booking_source',
            'promo_code', 'seats_reserved', 'adult_count', 'child_count',
            'selected_transport', 'selected_accommodation',
            'base_price', 'total_adult_price', 'total_child_price',
            'discount_amount', 'total_discount_amount', 'bonus_used_amount',
            'final_price_paid', 'referral_partner', 'status',
            'approved_by', 'approved_at', 'expires_at', 'cancel_reason',
            'comment', 'created_at', 'pricing_breakdown'
        ]
    
    def get_pricing_breakdown(self, obj):
        """Получение детализированной разбивки цены"""
        return obj.calculate_detailed_pricing()