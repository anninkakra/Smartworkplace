"""
URL configuration for smart_office project.
Main URL router that includes all app-specific URLs.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    # Admin interface
    path('admin/', admin.site.urls),
    
    # API v1 routes
    path('api/v1/auth/', include('apps.accounts.urls')),
    path('api/v1/hr/', include('apps.hr.urls')),
    path('api/v1/documents/', include('apps.documents.urls')),
    path('api/v1/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
