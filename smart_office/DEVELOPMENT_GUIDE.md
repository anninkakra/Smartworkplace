# DEVELOPMENT_GUIDE.md -  Smart Office Development Guide

## Development Environment Setup

### Prerequisites
- Python 3.11+
- MySQL 8.0 (or use Docker)
- Redis 7 (or use Docker)
- Git

### Initial Setup

1. **Clone and enter directory:**
```bash
git clone <repo> && cd smart-office
```

2. **Run startup script:**
```bash
chmod +x scripts/startup.sh
./scripts/startup.sh
```

3. **Create .env from template:**
```bash
cp .env.example .env
```

4. **Start development server:**
```bash
python manage.py runserver
# Server at http://localhost:8000
```

5. **In another terminal, start Celery:**
```bash
source venv/bin/activate
celery -A smart_office worker -l info
```

## Project Structure

- `smart_office/settings/` - Django configuration split by environment
- `apps/` - Django applications (accounts, hr, documents)
- `static/` - CSS, JS, images
- `media/` - User uploads
- `logs/` - Application logs

## Making Changes

### Creating a Model
1. Edit `apps/[app]/models.py`
2. Run: `python manage.py makemigrations [app]`
3. Run: `python manage.py migrate`

### Creating API Endpoints
1. Create serializer in `apps/[app]/serializers.py`
2. Create viewset in `apps/[app]/views.py`
3. Register in `apps/[app]/urls.py` using DefaultRouter
4. Test with Django Shell or Postman

### Running Tests
```bash
pytest                          # Run all tests
pytest apps/hr/tests.py        # Run specific app tests
pytest --cov=apps             # Show coverage
```

## Code Style

```bash
# Format code
black .

# Check style
flake8 apps/

# Sort imports
isort .
```

## Debugging

### Django Shell
```bash
python manage.py shell
>>> from apps.accounts.models import CustomUser
>>> user = CustomUser.objects.first()
>>> print(user)
```

### Celery Task
```bash
# In shell
from apps.hr.tasks import send_leave_notification
send_leave_notification.delay(1, 'SUBMITTED')
```

### Database Query Logging
Add to `.env`:
```
DEBUG=True
```

## Common Issues

**Database connection error:**
```bash
# Check MySQL is running
mysql -u smartoffice -p
```

**Celery tasks not running:**
```bash
# Ensure Redis is running
redis-cli ping
# Should return: PONG
```

**MFA issue:**
```bash
python manage.py shell
from django_otp.plugins.otp_totp.models import TOTP
TOTP.objects.all().delete()  # Reset if needed
```

## Next Steps

- Read [README.md](README.md) for architecture
- Check [API Reference](README.md#-api-endpoint-reference)
- Review [Contributing Guide](README.md#-contributing-guidelines)
