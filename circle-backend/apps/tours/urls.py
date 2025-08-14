from django.urls import path
from rest_framework.routers import DefaultRouter
from .api import TourViewSet, TourCategoryViewSet, TourWishlistViewSet
from .api import PromotionViewSet, PromoCodeViewSet, get_active_stories

router = DefaultRouter()
router.register(r'tours', TourViewSet, basename='tour')
router.register(r'categories', TourCategoryViewSet, basename='tour-category')
router.register(r'wishlist', TourWishlistViewSet, basename='tour-wishlist')

router.register(r'promotions', PromotionViewSet, basename='promotion')
router.register(r'promocodes', PromoCodeViewSet, basename='promocode')

urlpatterns = [
    path('stories/', get_active_stories, name='get_active_stories'),
] + router.urls

