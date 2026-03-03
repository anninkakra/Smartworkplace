"""
Production settings for smart_office.
Used in production deployment.
"""
from .base import *  # noqa

# SECURITY: Production must have DEBUG = False
DEBUG = False

# SECURITY: Set ALLOWED_HOSTS from environment
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['smartoffice.com', 'www.smartoffice.com'])

# SECURITY: Enforce HTTPS in production
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Database: Use MySQL as configured in .env
DATABASES = {
    'default': env.db(
        'DATABASE_URL',
        default='mysql://smartoffice:password@db:3306/smartoffice_db'
    )
}

# Email backend: SMTP required in production
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = env('EMAIL_HOST')
EMAIL_PORT = env.int('EMAIL_PORT')
EMAIL_HOST_USER = env('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD')
EMAIL_USE_TLS = env.bool('EMAIL_USE_TLS', default=True)

# Celery: Use Redis broker and backend (not eager mode)
CELERY_TASK_ALWAYS_EAGER = False

# REST Framework: Limited error details for security
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 50,
    'DEFAULT_FILTER_BACKENDS': [
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'EXCEPTION_HANDLER': 'apps.common.exceptions.custom_exception_handler',
}

# Static/Media files: Use S3 or GCS in production
USE_S3 = env.bool('USE_S3', default=True)

# CORS: Restrict to production domain
CORS_ALLOWED_ORIGINS = env.list(
    'CORS_ALLOWED_ORIGINS',
    default=['https://smartoffice.com', 'https://www.smartoffice.com']
)

# Logging: File-based logging for production
LOGGING['handlers']['production']['level'] = 'ERROR'
LOGGING['root']['handlers'] = ['production']
