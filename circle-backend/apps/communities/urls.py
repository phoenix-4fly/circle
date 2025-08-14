from rest_framework.routers import DefaultRouter
from . import api

router = DefaultRouter()
router.register(r'communities', api.CommunityViewSet, basename='community')

urlpatterns = router.urls 