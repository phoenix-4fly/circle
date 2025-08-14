from django.urls import path, include
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
# router.register(r'', ClientViewSet)

urlpatterns = [
    path('', include(router.urls)),
    # path('search/', ClientSearchView.as_view(), name='client-search'),
]