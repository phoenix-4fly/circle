from rest_framework import serializers
from .models import Promotion, PromoCode
from .models import (
    TourCategory,
    Tour,
    TourSchedule,
    TourProgram,
    TourProgramDay,
    TourProgramActivity,
    TourSession,
    TourParameterValue,
    TourWishlist,
)
from apps.media.models import Media
from apps.media.serializers import MediaSerializer
from apps.users.models import User
from apps.agencies.models import TravelAgency
from .models import Story


########################################
# Участники туров
########################################
class TourParticipantNewSerializer(serializers.ModelSerializer):
    sphere_name = serializers.SerializerMethodField()
    specialization_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'sphere_name', 'specialization_name', 'avatar']
    
    def get_sphere_name(self, obj):
        return obj.sphere.name if obj.sphere else None
    
    def get_specialization_name(self, obj):
        return obj.specialization.name if obj.specialization else None

# Алиас для обратной совместимости
TourParticipantSerializer = TourParticipantNewSerializer


########################################
# Категории туров
########################################
class TourCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TourCategory
        fields = ['id', 'name', 'description']


########################################
# Агентства для туров
########################################
class TourAgencySerializer(serializers.ModelSerializer):
    class Meta:
        model = TravelAgency
        fields = ['id', 'name', 'logo']





########################################
# Акции и промокоды
########################################
class PromotionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = [
            'id',
            'session',
            'name',
            'description',
            'discount_percent',
            'discount_amount',
            'valid_from',
            'valid_until',
            'is_active',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class PromoCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromoCode
        fields = [
            'id',
            'code',
            'session',
            'description',
            'discount_percent',
            'discount_amount',
            'usage_limit',
            'used_count',
            'valid_from',
            'valid_until',
            'is_active',
            'created_at'
        ]
        read_only_fields = ['id', 'used_count', 'created_at']


########################################
# Расписание по дням
########################################
class TourScheduleSerializer(serializers.ModelSerializer):
    image = MediaSerializer(read_only=True)

    class Meta:
        model = TourSchedule
        fields = ['id', 'day_number', 'title', 'description', 'image']


########################################
# Новая система программы тура
########################################

class TourProgramActivitySerializer(serializers.ModelSerializer):
    duration_display = serializers.ReadOnlyField()
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    
    class Meta:
        model = TourProgramActivity
        fields = [
            'id', 'order', 'time', 'title', 'description', 'location',
            'activity_type', 'activity_type_display', 'duration_minutes', 
            'duration_display', 'cost_info', 'booking_required', 'notes'
        ]


class TourProgramDaySerializer(serializers.ModelSerializer):
    activities = TourProgramActivitySerializer(many=True, read_only=True)
    main_image = MediaSerializer(read_only=True)
    duration_display = serializers.ReadOnlyField()
    meals_display = serializers.ReadOnlyField()
    difficulty_level_display = serializers.CharField(source='get_difficulty_level_display', read_only=True)
    meals_included_display = serializers.CharField(source='get_meals_included_display', read_only=True)
    
    class Meta:
        model = TourProgramDay
        fields = [
            'id', 'day_number', 'title', 'description',
            'start_time', 'end_time', 'duration_display',
            'starting_location', 'ending_location', 'transport_info',
            'meals_included', 'meals_included_display', 'meals_display',
            'accommodation_info', 'main_image', 'distance_km',
            'difficulty_level', 'difficulty_level_display',
            'activities', 'created_at', 'updated_at'
        ]


class TourProgramSerializer(serializers.ModelSerializer):
    days = TourProgramDaySerializer(many=True, read_only=True)
    total_days = serializers.ReadOnlyField()
    
    class Meta:
        model = TourProgram
        fields = [
            'id', 'overview', 'important_notes', 'total_days',
            'days', 'created_at', 'updated_at'
        ]





########################################
# Сессии (конкретные даты выездов)
########################################
class TourSessionSerializer(serializers.ModelSerializer):
    available_seats = serializers.IntegerField(read_only=True)
    max_participants = serializers.IntegerField(source='capacity', read_only=True)
    current_participants = serializers.SerializerMethodField()
    promotions = PromotionSerializer(many=True, read_only=True)
    promo_codes = PromoCodeSerializer(many=True, read_only=True)
    final_price = serializers.SerializerMethodField()
    is_upcoming = serializers.SerializerMethodField()

    class Meta:
        model = TourSession
        fields = [
            'id',
            'date_start',
            'date_end',
            'price_override',
            'is_active',
            'available_seats',
            'max_participants',
            'current_participants',
            'final_price',
            'is_upcoming',
            'promotions',
            'promo_codes',
        ]
    
    def get_current_participants(self, obj):
        return obj.capacity - obj.available_seats
    
    def get_final_price(self, obj):
        """Возвращает финальную цену: price_override если есть, иначе base_price тура"""
        if obj.price_override:
            return obj.price_override
        return obj.tour.base_price
    
    def get_is_upcoming(self, obj):
        """Проверяет, является ли сессия предстоящей"""
        from datetime import date
        today = date.today()
        return obj.date_start >= today
    
    


########################################
# Параметры тура (расстояние, сложность)
########################################
class TourParameterValueSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='parameter_definition.name', read_only=True)
    unit = serializers.CharField(source='parameter_definition.unit', read_only=True)
    data_type = serializers.CharField(source='parameter_definition.data_type', read_only=True)

    class Meta:
        model = TourParameterValue
        fields = ['id', 'name', 'value', 'unit', 'data_type']


########################################
# Участники тура (аватарки)
########################################
class TourParticipantSerializer(serializers.ModelSerializer):
    avatar = serializers.ImageField(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'avatar']


########################################
# Список туров (для витрины)
########################################
class TourListSerializer(serializers.ModelSerializer):
    category = TourCategorySerializer(source='type', read_only=True)
    agency = TourAgencySerializer(read_only=True)
    main_image = MediaSerializer(read_only=True)
    participants = serializers.SerializerMethodField()
    is_wishlisted = serializers.SerializerMethodField()
    
    class Meta:
        model = Tour
        fields = [
            'id',
            'title',
            'slug',
            'category',
            'agency',
            'price_from',
            'duration_days',
            'main_image',
            'participants',
            'is_wishlisted',
            'is_active'
        ]
    
    def get_participants(self, obj):
        # Получаем подтвержденные бронирования для тура
        from apps.bookings.models import Booking
        bookings = Booking.objects.filter(
            tour=obj, 
            status='paid'
        ).select_related('user', 'user__sphere', 'user__specialization')
        
        users = [booking.user for booking in bookings]
        return TourParticipantNewSerializer(users, many=True, context=self.context).data
    
    def get_is_wishlisted(self, obj):
        """Проверяет находится ли тур в wishlist текущего пользователя"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return TourWishlist.is_in_wishlist(request.user, obj)


########################################
# Детальная страница тура
########################################
class TourDetailSerializer(serializers.ModelSerializer):
    category = TourCategorySerializer(source='type', read_only=True)
    upcoming_sessions = serializers.SerializerMethodField()
    main_image = MediaSerializer(read_only=True)
    gallery = MediaSerializer(many=True, read_only=True)
    schedule = TourScheduleSerializer(many=True, read_only=True)  # Старая система (deprecated)
    program = TourProgramSerializer(read_only=True)  # Новая система программы тура
    sessions = TourSessionSerializer(many=True, read_only=True)
    parameter_values = TourParameterValueSerializer(many=True, read_only=True)
    participants = serializers.SerializerMethodField()
    is_wishlisted = serializers.SerializerMethodField()

    class Meta:
        model = Tour
        fields = [
            'id',
            'title',
            'slug',
            'description',
            'category',
            'price_from',
            'base_price',
            'duration_days',
            'duration_nights',
            'distance_from_tashkent_km',
            'transport',
            'main_image',
            'gallery',
            'schedule',  # Старая система (deprecated)
            'program',   # Новая система программы тура
            'sessions',
            'upcoming_sessions',
            'parameter_values',
            'participants',
            'is_wishlisted',
            'is_active'
        ]
    
    def get_participants(self, obj):
        # Получаем подтвержденные бронирования для тура
        from apps.bookings.models import Booking
        bookings = Booking.objects.filter(
            tour=obj, 
            status='paid'
        ).select_related('user', 'user__sphere', 'user__specialization')
        
        users = [booking.user for booking in bookings]
        return TourParticipantNewSerializer(users, many=True, context=self.context).data
    
    def get_is_wishlisted(self, obj):
        """Проверяет находится ли тур в wishlist текущего пользователя"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return TourWishlist.is_in_wishlist(request.user, obj)
    
    def get_upcoming_sessions(self, obj):
        """Получить только предстоящие активные сессии, отсортированные по дате"""
        from datetime import date
        today = date.today()
        
        upcoming_sessions = obj.sessions.filter(
            is_active=True,
            date_start__gte=today
        ).order_by('date_start')
        
        return TourSessionSerializer(upcoming_sessions, many=True, context=self.context).data


class StorySerializer(serializers.ModelSerializer):
    """Сериализатор для сторисов туров"""
    
    tour_id = serializers.IntegerField(source='tour.id', read_only=True)
    tour_title = serializers.CharField(source='tour.title', read_only=True)
    tour_slug = serializers.CharField(source='tour.slug', read_only=True)
    tour_price = serializers.DecimalField(
        source='tour.price_from', 
        max_digits=10, 
        decimal_places=2, 
        read_only=True
    )
    tour_duration = serializers.IntegerField(source='tour.duration_days', read_only=True)
    
    # Информация о медиа (видео или картинка)
    video_url = serializers.SerializerMethodField()
    video_title = serializers.SerializerMethodField() 
    image_url = serializers.SerializerMethodField()
    image_title = serializers.SerializerMethodField()
    media_type = serializers.SerializerMethodField()
    
    # Информация об агентстве
    agency_id = serializers.IntegerField(source='tour.agency.id', read_only=True)
    agency_name = serializers.CharField(source='tour.agency.name', read_only=True)
    agency_logo = serializers.SerializerMethodField()
    
    def get_agency_logo(self, obj):
        if obj.tour.agency.logo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.tour.agency.logo.url)
            return f"http://localhost:8000{obj.tour.agency.logo.url}"
        return None
    
    def get_video_url(self, obj):
        if obj.video and obj.video.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.video.file.url)
            return f"http://localhost:8000{obj.video.file.url}"
        return None
        
    def get_video_title(self, obj):
        return obj.video.title if obj.video else None
        
    def get_image_url(self, obj):
        if obj.image and obj.image.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.file.url)
            return f"http://localhost:8000{obj.image.file.url}"
        return None
        
    def get_image_title(self, obj):
        return obj.image.title if obj.image else None
        
    def get_media_type(self, obj):
        if obj.video:
            return 'video'
        elif obj.image:
            return 'image'
        return None
    
    class Meta:
        model = Story
        fields = [
            'id',
            'title', 
            'description',
            'order',
            'video_url',
            'video_title',
            'image_url',
            'image_title',
            'media_type',
            'agency_id',
            'agency_name',
            'agency_logo',
            'tour_id',
            'tour_title', 
            'tour_slug',
            'tour_price',
            'tour_duration',
            'created_at'
        ]

