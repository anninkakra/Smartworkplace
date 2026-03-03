"""URLs for documents app."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FileUploadViewSet, DocumentTemplateViewSet

app_name = 'documents'

router = DefaultRouter()
router.register(r'uploads', FileUploadViewSet, basename='file-upload')
router.register(r'templates', DocumentTemplateViewSet, basename='template')

urlpatterns = [
    path('', include(router.urls)),
]
