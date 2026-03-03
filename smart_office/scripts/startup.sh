#!/bin/bash
# Startup script for Smart Office development

echo "🚀 Starting Smart Office Development Environment..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "✅ Created .env from template. Please update with your settings."
fi

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install requirements
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py migrate

# Create superuser if doesn't exist
echo "👤 Setting up admin user..."
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@smartoffice.local', 'admin123')
    print("✅ Created admin user (username: admin, password: admin123)")
else:
    print("✅ Admin user already exists")
END

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Smart Office is ready!"
echo ""
echo "📋 Next steps:"
echo "1. Start development server: python manage.py runserver"
echo "2. Start Celery worker (in another terminal): celery -A smart_office worker -l info"
echo "3. Visit admin panel: http://localhost:8000/admin/"
echo ""
echo "Admin credentials: admin / admin123"
