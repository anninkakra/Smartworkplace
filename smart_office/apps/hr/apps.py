"""HR app config."""
from django.apps import AppConfig


class HrConfig(AppConfig):
    """Configuration for HR application."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.hr'
    verbose_name = 'HR & Leave Management'
