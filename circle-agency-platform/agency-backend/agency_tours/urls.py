from django.urls import path, include
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
# router.register(r'', TourViewSet)
# router.register(r'sessions', TourSessionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]