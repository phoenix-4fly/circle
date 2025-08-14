# URL patterns для users API
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api import AuthViewSet, AgencyUserViewSet, AgencyClientViewSet

router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', AgencyUserViewSet, basename='agency-user')
router.register(r'clients', AgencyClientViewSet, basename='agency-client')

urlpatterns = [
    path('', include(router.urls)),
]