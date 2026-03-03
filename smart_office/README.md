# Smart Office - Paperless Workflow Management Platform

![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=flat-square&logo=python)
![Django](https://img.shields.io/badge/Django-4.2+-092E20?style=flat-square&logo=django)
![DRF](https://img.shields.io/badge/DRF-3.14+-a30000?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-4479A1?style=flat-square&logo=mysql)
![License](https://img.shields.io/badge/License-MIT-428f7e?style=flat-square)

---

## 🎯 Executive Summary

**Smart Office** is a production-ready, enterprise-grade **Paperless Workflow Management Platform** designed for corporate environments. It provides a comprehensive, scalable solution for managing HR workflows, leave management, document handling, and employee processes in a fully digital, security-forward manner.

### Target Audience
- **Mid-to-large enterprises** transitioning to paperless workflows
- **HR departments** managing leave, approvals, and employee records
- **Organizations** requiring secure document management and MFA-enabled access

### Key Value Propositions
✅ **100% Paperless** - Digital workflows with full audit trails  
✅ **Enterprise Security** - MFA-enabled, role-based access control  
✅ **Scalable Architecture** - Microservices-ready with async task processing  
✅ **Cloud-Ready** - AWS S3 / Google Cloud Storage integration  
✅ **Production-Tested** - Docker containerization, health checks, monitoring ready  

---

## 🎨 Feature Set

### 👥 **Authentication & Security** (`accounts` module)
- ✅ Custom user model with corporate fields (employee ID, department, job title, phone)
- ✅ **TOTP-based MFA** (Time-based One-Time Password) using django-otp
- ✅ JWT token authentication (djangorestframework-simplejwt)
- ✅ Role-based access control (RBAC)
- ✅ Secure password management with strong validation
- ✅ Session management and token refresh

**Endpoints:**
- `POST /api/v1/auth/register/` - User registration
- `POST /api/v1/auth/login/` - Authenticate and get tokens
- `POST /api/v1/auth/mfa/setup/` - Initialize MFA (QR code + backup codes)
- `POST /api/v1/auth/mfa/verify/` - Verify TOTP and enable MFA
- `GET /api/v1/auth/profile/me/` - Get user profile
- `PUT /api/v1/auth/profile/me/` - Update user profile
- `POST /api/v1/auth/profile/change-password/` - Change password
- `POST /api/v1/auth/logout/` - Logout

---

### 🧾 **HR & Leave Management** (`hr` module)
**Core Models:**
- **Employee** - Employee records linked to users with manager relationships
- **LeaveType** - Configurable leave types (Annual, Sick, Casual, etc.)
- **LeaveRequest** - Leave applications with approval workflow
- **LeaveBalance** - Tracking of annual leave allocations and usage

**Features:**
- ✅ Leave request submission with document uploads
- ✅ Manager-based approval workflow
- ✅ Auto-calculation of leave balance on approval
- ✅ Email notifications (submission, approval, rejection)
- ✅ PDF confirmation letter generation (async via Celery)
- ✅ Leave history and balance reports
- ✅ Support for carry-over leaves

**Endpoints:**
- `GET /api/v1/hr/leave-types/` - List leave types
- `POST /api/v1/hr/leave-requests/` - Submit leave request
- `GET /api/v1/hr/leave-requests/` - View all leave requests (manager/admin)
- `GET /api/v1/hr/leave-requests/my-requests/` - View my leave requests
- `POST /api/v1/hr/leave-requests/{id}/approve/` - Approve leave
- `POST /api/v1/hr/leave-requests/{id}/reject/` - Reject leave
- `POST /api/v1/hr/leave-requests/{id}/cancel/` - Cancel leave
- `GET /api/v1/hr/leave-balance/` - View leave balance
- `GET /api/v1/hr/leave-balance/current-year/` - View current year balance
- `GET /api/v1/hr/employees/` - View employees (admin)

---

### 📄 **Document Management & Storage** (`documents` module)
**Features:**
- ✅ File upload to local storage / S3 / Google Cloud Storage
- ✅ Generic file association (attach documents to leave requests, etc.)
- ✅ File type detection and metadata tracking
- ✅ Archive/restore functionality
- ✅ PDF generation utilities (ReportLab & WeasyPrint)
- ✅ Download URL generation (pre-signed URLs for S3)

**Endpoints:**
- `POST /api/v1/documents/uploads/` - Upload file
- `GET /api/v1/documents/uploads/` - List files
- `GET /api/v1/documents/uploads/my-files/` - List user's files
- `GET /api/v1/documents/uploads/{id}/download/` - Get download link
- `POST /api/v1/documents/uploads/{id}/archive/` - Archive file
- `POST /api/v1/documents/uploads/{id}/restore/` - Restore file
- `GET /api/v1/documents/templates/` - List document templates

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       React Frontend (Port 3000)                │
│                  (Separate Repository/Deployment)              │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTPS/REST API
┌──────────────────────────▼──────────────────────────────────────┐
│                 Django REST Framework (Port 8000)               │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  API Layer - Consistent JSON Response Envelope             │ │
│  │  { "status": "success|error", "data": {...}, ... }        │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  ┌─────────────┐  ┌──────────┐  ┌───────────────┐              │
│  │  Accounts   │  │    HR    │  │  Documents    │              │
│  │   (Auth)    │  │ (Leave)  │  │  (Storage)    │              │
│  │   + MFA     │  │          │  │               │              │
│  └─────────────┘  └──────────┘  └───────────────┘              │
└──────────────────────────┬──────────────────────────────────────┘
         │                 │                    │
         ├─────────────────┼────────────────────┤
         ▼                 ▼                    ▼
    ┌────────┐        ┌─────────┐       ┌──────────────┐
    │ MySQL  │        │ Redis   │       │ S3 / GCS     │
    │  (8.0) │        │ (Cache) │       │ (Storage)    │
    └────────┘        └────┬────┘       └──────────────┘
                           │
                ┌──────────┴──────────┐
                ▼                     ▼
          ┌─────────────┐      ┌────────────┐
          │   Celery    │      │   Flower   │
          │   Worker    │      │ (Monitor)  │
          └─────────────┘      └────────────┘
             (Async Tasks)     (Port 5555)
```

---

## 🚀 Quick Start Guide

### Prerequisites
- Docker & Docker Compose (recommended)
- Python 3.11+ (for local development)
- MySQL 8.0 (if not using Docker)
- Redis 7 (if not using Docker)

### Option 1: Docker Compose (Recommended for Production)

1. **Clone the repository:**
```bash
git clone https://github.com/your-org/smart-office.git
cd smart-office
```

2. **Create `.env` file from template:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Start all services:**
```bash
docker-compose up -d
```

4. **Initialize database and create admin user:**
```bash
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

5. **Access the application:**
- **Django Admin:** http://localhost:8000/admin/
- **Flower (Celery Monitor):** http://localhost:5555/

---

### Option 2: Local Development Setup

1. **Clone and navigate to project:**
```bash
git clone https://github.com/your-org/smart-office.git
cd smart-office
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Create `.env` file:**
```bash
cp .env.example .env
# For local dev, the default SQLite database will be used
```

5. **Run migrations:**
```bash
python manage.py migrate
```

6. **Create superuser:**
```bash
python manage.py createsuperuser
```

7. **Start development server:**
```bash
python manage.py runserver
# Server runs on http://localhost:8000
```

8. **Start Celery worker (in separate terminal):**
```bash
celery -A smart_office worker -l info
```

---

## 📚 API Endpoint Reference

### Response Format
All endpoints follow a consistent JSON envelope:

```json
{
  "status": "success|error",
  "data": { ... },
  "message": "Human-readable message"
}
```

### Authentication
Include JWT token in request header:
```
Authorization: Bearer <access_token>
```

### Complete Endpoint Table

| Method | Endpoint | Description | Auth Required | Role |
|--------|----------|-------------|---------------|----|
| **AUTHENTICATION** |
| POST | `/api/v1/auth/register/` | Register new user | ❌ | Public |
| POST | `/api/v1/auth/login/` | Authenticate & get tokens | ❌ | Public |
| POST | `/api/v1/auth/token/refresh/` | Refresh access token | ✅ | User |
| POST | `/api/v1/auth/mfa/setup/` | Initialize MFA setup | ✅ | User |
| POST | `/api/v1/auth/mfa/verify/` | Verify TOTP and enable MFA | ✅ | User |
| GET | `/api/v1/auth/profile/me/` | Get current user profile | ✅ | User |
| PUT | `/api/v1/auth/profile/me/` | Update user profile | ✅ | User |
| POST | `/api/v1/auth/profile/change-password/` | Change password | ✅ | User |
| POST | `/api/v1/auth/logout/` | Logout (invalidate tokens) | ✅ | User |
| **LEAVE MANAGEMENT** |
| POST | `/api/v1/hr/leave-requests/` | Submit leave request | ✅ | Employee |
| GET | `/api/v1/hr/leave-requests/` | List leave requests | ✅ | Manager/Admin |
| GET | `/api/v1/hr/leave-requests/my-requests/` | Get my leave requests | ✅ | Employee |
| GET | `/api/v1/hr/leave-requests/{id}/` | Get leave request details | ✅ | Employee/Manager |
| POST | `/api/v1/hr/leave-requests/{id}/approve/` | Approve leave request | ✅ | Manager/Admin |
| POST | `/api/v1/hr/leave-requests/{id}/reject/` | Reject leave request | ✅ | Manager/Admin |
| POST | `/api/v1/hr/leave-requests/{id}/cancel/` | Cancel leave request | ✅ | Employee/Admin |
| GET | `/api/v1/hr/leave-types/` | List leave types | ✅ | User |
| GET | `/api/v1/hr/leave-balance/` | Get leave balance | ✅ | Employee |
| GET | `/api/v1/hr/leave-balance/current-year/` | Get current year balance | ✅ | Employee |
| GET | `/api/v1/hr/employees/` | List employees | ✅ | Admin |
| **DOCUMENT MANAGEMENT** |
| POST | `/api/v1/documents/uploads/` | Upload document | ✅ | User |
| GET | `/api/v1/documents/uploads/` | List all files | ✅ | Admin |
| GET | `/api/v1/documents/uploads/my-files/` | List my files | ✅ | User |
| GET | `/api/v1/documents/uploads/{id}/download/` | Get download URL | ✅ | User |
| POST | `/api/v1/documents/uploads/{id}/archive/` | Archive file | ✅ | User |
| POST | `/api/v1/documents/uploads/{id}/restore/` | Restore file | ✅ | User |
| GET | `/api/v1/documents/templates/` | List document templates | ✅ | User |

---

## 🔐 Environment Variables Reference

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| **Django Settings** |
| `SECRET_KEY` | Django secret key (change in production!) | `your-super-secret-key` | ✅ |
| `DEBUG` | Debug mode (False in production) | `False` | ✅ |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `localhost,127.0.0.1` | ✅ |
| `ENVIRONMENT` | Environment type | `production` | ✅ |
| **Database** |
| `DATABASE_URL` | MySQL connection string | `mysql://user:pass@localhost:3306/db` | ✅ |
| **Storage** |
| `USE_S3` | Enable AWS S3 storage | `True` | ❌ |
| `AWS_ACCESS_KEY_ID` | AWS access key | `AKIAIOSFODNN7EXAMPLE` | ❌ |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | `wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY` | ❌ |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket name | `smartoffice-bucket` | ❌ |
| `USE_GCS` | Enable Google Cloud Storage | `False` | ❌ |
| `GCS_BUCKET_NAME` | GCS bucket name | `smartoffice-gcs` | ❌ |
| **Email** |
| `EMAIL_BACKEND` | Email backend | `django.core.mail.backends.smtp.EmailBackend` | ✅ |
| `EMAIL_HOST` | SMTP server | `smtp.gmail.com` | ✅ |
| `EMAIL_PORT` | SMTP port | `587` | ✅ |
| `EMAIL_HOST_USER` | SMTP user/email | `noreply@company.com` | ✅ |
| `EMAIL_HOST_PASSWORD` | SMTP password | `password123` | ✅ |
| `EMAIL_USE_TLS` | Use TLS encryption | `True` | ✅ |
| `DEFAULT_FROM_EMAIL` | Default from email | `noreply@smartoffice.com` | ✅ |
| **Celery & Redis** |
| `CELERY_BROKER_URL` | Celery broker (Redis) | `redis://localhost:6379/0` | ✅ |
| `CELERY_RESULT_BACKEND` | Celery result backend | `redis://localhost:6379/0` | ✅ |
| **JWT** |
| `JWT_ACCESS_TOKEN_LIFETIME` | JWT access token lifetime (minutes) | `15` | ✅ |
| `JWT_REFRESH_TOKEN_LIFETIME` | JWT refresh token lifetime (days) | `7` | ✅ |
| **CORS** |
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed origins | `http://localhost:3000,https://example.com` | ✅ |

---

## 📁 Project Structure & File Reference

```
smart_office/
├── manage.py                          # Django management command
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variables template
├── Dockerfile                         # Docker build configuration
├── docker-compose.yml                 # Multi-container orchestration
│
├── smart_office/                      # Main Django package
│   ├── __init__.py
│   ├── settings/                      # Django settings
│   │   ├── base.py                    # Base settings (shared)
│   │   ├── development.py             # Development overrides
│   │   └── production.py              # Production overrides
│   ├── urls.py                        # Main URL router
│   ├── wsgi.py                        # WSGI entry point for production
│   └── celery.py                      # Celery app configuration
│
├── apps/                              # Application modules
│   │
│   ├── accounts/                      # User authentication & MFA
│   │   ├── models.py                  # CustomUser model
│   │   ├── serializers.py             # DRF serializers
│   │   ├── views.py                   # API views
│   │   ├── urls.py                    # App URLs
│   │   ├── admin.py                   # Django admin config
│   │   ├── apps.py                    # App configuration
│   │   └── __init__.py
│   │
│   ├── hr/                            # HR & Leave Management
│   │   ├── models.py                  # Employee, LeaveType, requests, balance
│   │   ├── serializers.py             # Serializers for leave data
│   │   ├── views.py                   # Leave management views
│   │   ├── urls.py                    # HR URLs
│   │   ├── tasks.py                   # Celery async tasks
│   │   ├── admin.py                   # Admin configuration
│   │   ├── apps.py                    # App configuration
│   │   └── __init__.py
│   │
│   └── documents/                     # File & Document Management
│       ├── models.py                  # FileUpload, DocumentTemplate
│       ├── serializers.py             # File serializers
│       ├── views.py                   # File upload/download views
│       ├── urls.py                    # Document URLs
│       ├── utils.py                   # PDF generation utilities
│       ├── admin.py                   # Admin configuration
│       ├── apps.py                    # App configuration
│       └── __init__.py
│
├── staticfiles/                       # Collected static files (production)
├── media/                             # User-uploaded files
├── logs/                              # Application logs
│
└── README.md                          # This file
```

---

## 🤝 Contributing Guidelines

### Branch Naming Convention
```
feature/brief-description              # New features
bugfix/issue-number-description        # Bug fixes
hotfix/critical-issue                  # Production hotfixes
refactor/component-name                # Code refactoring
docs/update-description                # Documentation updates
```

### Commit Message Format
Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): subject

body (optional)

footer (optional)
```

**Types:** `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

**Examples:**
```
feat(auth): add MFA verification endpoint
fix(hr): correct leave balance calculation for carry-over
docs(readme): update deployment instructions
```

### Pull Request Workflow
1. **Create feature branch** from `develop`
2. **Make commits** following commit guidelines
3. **Write/update tests** for new functionality
4. **Update README.md** if needed
5. **Submit PR** with clear description
6. **Code review** by team lead
7. **Merge to develop** after approval
8. **Release to main** only for production deployments

### Testing
```bash
# Run tests
pytest

# Run with coverage
pytest --cov=apps

# Run specific test module
pytest apps/hr/tests.py
```

### Code Quality
```bash
# Format code
black .

# Check code style
flake8 apps/

# Sort imports
isort .
```

---

## 🐳 Docker Commands Reference

### Build and Run
```bash
# Build images
docker-compose build

# Start all services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f web
docker-compose logs -f celery
```

### Database Management
```bash
# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Backup database
docker-compose exec db mysqldump -u smartoffice -ppassword smartoffice_db > backup.sql
```

### Clear Cache/Celery
```bash
# Purge Redis cache
docker-compose exec redis redis-cli FLUSHALL

# Clear Celery queue
docker-compose exec celery celery -A smart_office purge -f
```

---

## 📊 Monitoring & Maintenance

### Health Checks
- **Web:** http://localhost:8000/admin/ (requires authentication)
- **Flower:** http://localhost:5555/ (Celery task monitor)
- **Database:** Health check every 30s in docker-compose
- **Redis:** Health check as part of docker-compose

### Common Operations

**Check application logs:**
```bash
docker-compose logs -f web
```

**Database backup:**
```bash
docker-compose exec db mysqldump -u smartoffice -ppassword smartoffice_db > backup.sql
```

**Restore database:**
```bash
docker-compose exec -T db mysql -u smartoffice -ppassword smartoffice_db < backup.sql
```

---

## 🔒 Security Best Practices

✅ **Implemented:**
- Strong password validation (12+ characters, uppercase, numbers, special chars)
- HTTPS enforcement in production (SECURE_SSL_REDIRECT)
- HSTS headers for all HTTPS responses
- CSRF protection on all state-changing requests
- XSS protection (Content Security Policy headers)
- SQL injection prevention (Django ORM)
- CORS restricted to trusted origins
- MFA (TOTP) support
- Secure JWT token handling with rotation

**Additional Recommendations:**
- ⚠️ Rotate `SECRET_KEY` regularly
- ⚠️ Use env variables for sensitive data (never commit to repo)
- ⚠️ Enable HTTPS in production
- ⚠️ Configure allowed hosts for your domain
- ⚠️ Set up rate limiting on API endpoints
- ⚠️ Monitor logs for suspicious activity
- ⚠️ Regular security audits
- ⚠️ Keep dependencies updated

---

## 📝 Deployment Checklist

- [ ] Update `.env` with production values
- [ ] Set `DEBUG=False`
- [ ] Set `ALLOWED_HOSTS` correctly
- [ ] Change `SECRET_KEY` to a new random value
- [ ] Configure MySQL database in production
- [ ] Set up Redis for Celery
- [ ] Configure email backend (SMTP)
- [ ] Enable S3/GCS if using cloud storage
- [ ] Set up HTTPS with SSL certificates
- [ ] Configure logging and monitoring
- [ ] Run `python manage.py collectstatic`
- [ ] Run database migrations
- [ ] Load initial data (leave types, templates)
- [ ] Create superuser for admin access
- [ ] Test all API endpoints
- [ ] Set up monitoring/alerting

---

## 🆘 Troubleshooting

### "Database connection refused"
```
Solution: Ensure MySQL service is running and DATABASE_URL is correct
docker-compose ps  # Check container status
```

### "Celery tasks not executing"
```
Solution: Check Redis connection and Celery worker logs
docker-compose logs celery
# Verify CELERY_BROKER_URL and CELERY_RESULT_BACKEND
```

### "MFA QR code not generating"
```
Solution: Ensure qrcode and PIL are installed
pip install qrcode pillow
```

### "Static files not served"
```
Solution: Run collectstatic
python manage.py collectstatic --noinput
```

---

## 📄 License

This project is licensed under the **MIT License** - see [LICENSE](LICENSE) file for details.

---

## 👥 Support & Contact

For issues, questions, or suggestions:
- **Issues:** GitHub Issues
- **Email:** support@smartoffice.com
- **Documentation:** https://smartoffice-docs.com

---

## 🎓 Learning Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [Docker Compose](https://docs.docker.com/compose/)

---

**Version:** 1.0.0  
**Last Updated:** 2026-03-03  
**Status:** Production Ready ✅
