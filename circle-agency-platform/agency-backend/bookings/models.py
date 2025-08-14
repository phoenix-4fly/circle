# Proxy модели для Bookings в Agency Platform API
from django.db import models
from django.utils import timezone
from users.models import User, AgencyUserProfile, AgencyClient


class Booking(models.Model):
    """Proxy модель для Booking из circle-backend"""
    
    STATUS_CHOICES = [
        ("requested", "Заявка отправлена"),
        ("approved", "Подтверждена менеджером"),
        ("paid", "Оплачено"),
        ("cancelled", "Отменена"),
        ("expired", "Просрочена"),
    ]

    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name="bookings")
    tour = models.ForeignKey('tours.Tour', on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    session = models.ForeignKey('tours.TourSession', on_delete=models.CASCADE, related_name="bookings")
    seats_reserved = models.PositiveIntegerField(default=1)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bonus_used_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    final_price_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    selected_transport = models.CharField(max_length=100, blank=True)
    selected_accommodation = models.CharField(max_length=100, blank=True)
    comment = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="requested")
    
    # Дополнительные поля для Agency Platform
    booking_number = models.CharField(max_length=20, blank=True)
    agency_client = models.ForeignKey('users.AgencyClient', on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    created_by_agency_user = models.ForeignKey('users.AgencyUserProfile', on_delete=models.SET_NULL, null=True, blank=True, related_name='created_bookings')
    
    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey('users.User', null=True, blank=True, on_delete=models.SET_NULL, related_name="approved_bookings")
    expires_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.TextField(blank=True)

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'bookings_booking'
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} → {self.session.tour.title} ({self.status})"


class CircleRequest(models.Model):
    """Proxy модель для CircleRequest из circle-backend"""
    
    REQUEST_STATUSES = [
        ('pending', 'Ожидает рассмотрения'),
        ('accepted', 'Принята'),
        ('rejected', 'Отклонена'),
        ('expired', 'Истекла'),
    ]
    
    agency = models.ForeignKey('agencies.TravelAgency', on_delete=models.CASCADE, related_name='circle_requests')
    circle_user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='circle_requests')
    tour = models.ForeignKey('tours.Tour', on_delete=models.CASCADE, related_name='circle_requests')
    session = models.ForeignKey('tours.TourSession', on_delete=models.CASCADE, related_name='circle_requests')
    participants_count = models.PositiveIntegerField(default=1)
    special_requirements = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=REQUEST_STATUSES, default='pending')
    response_message = models.TextField(blank=True)
    handled_by = models.ForeignKey('users.AgencyUserProfile', on_delete=models.SET_NULL, null=True, blank=True, related_name='handled_requests')
    created_booking = models.OneToOneField(Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name='circle_request')
    created_at = models.DateTimeField(auto_now_add=True)
    handled_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()

    class Meta:
        managed = True  # Должно быть True для правильной работы
        db_table = 'bookings_circlerequest'
        ordering = ['-created_at']

    def __str__(self):
        return f"Заявка от {self.circle_user.full_name} на {self.tour.title}"