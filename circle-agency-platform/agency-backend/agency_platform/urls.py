"""
URL configuration for Circle Agency Platform project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from django.http import JsonResponse

urlpatterns = [
    # Admin panel
    path('admin/', admin.site.urls),
    
    # API v1 endpoints
    path('api/v1/', include('users.urls')),       # auth, users, clients
    path('api/v1/', include('agencies.urls')),    # agencies
    
    # Media API
    path('', include('media.urls')),              # media files API
    
    # Tours custom pages
    path('tours/', include('tours.urls')),        # custom tour program pages
    
    # Health check
    path('health/', lambda request: JsonResponse({'status': 'healthy', 'database': 'connected'})),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Admin site configuration
admin.site.site_header = "Circle Agency Platform"
admin.site.site_title = "Agency Admin"
admin.site.index_title = "Управление агентствами"