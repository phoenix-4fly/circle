from django.urls import path, include
from rest_framework.routers import DefaultRouter

router = DefaultRouter()

urlpatterns = [
    path('', include(router.urls)),
    # path('dashboard/', DashboardView.as_view(), name='dashboard'),
    # path('sales/', SalesAnalyticsView.as_view(), name='sales-analytics'),
    # path('clients/', ClientAnalyticsView.as_view(), name='client-analytics'),
]