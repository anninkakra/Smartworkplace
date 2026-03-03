"""Documents app config."""
from django.apps import AppConfig


class DocumentsConfig(AppConfig):
    """Configuration for documents application."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.documents'
    verbose_name = 'File Management & Storage'
