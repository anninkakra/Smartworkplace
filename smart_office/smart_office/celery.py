"""
Celery configuration for smart_office project.
Asynchronous task queue for email notifications, PDF generation, etc.
"""
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_office.settings.development')

app = Celery('smart_office')

# Load configuration from Django settings with CELERY namespace
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all registered Django apps
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    """Test task for debugging Celery."""
    print(f'Request: {self.request!r}')
