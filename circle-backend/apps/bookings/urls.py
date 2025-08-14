from rest_framework.routers import DefaultRouter
from . import api

router = DefaultRouter()
router.register(r'bookings', api.BookingViewSet, basename='booking')
router.register(r'reservations', api.BookingReservationViewSet, basename='reservation')
router.register(r'circle-requests', api.CircleRequestViewSet, basename='circle-request')
router.register(r'external-requests', api.ExternalBookingRequestViewSet, basename='external-request')
router.register(r'common-clients', api.CommonClientViewSet, basename='common-client')

urlpatterns = router.urls