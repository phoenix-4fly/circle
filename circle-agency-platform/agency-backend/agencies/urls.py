# URL patterns для agencies API
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api import TravelAgencyViewSet

router = DefaultRouter()
router.register(r'agencies', TravelAgencyViewSet, basename='agency')

urlpatterns = [
    path('', include(router.urls)),
]