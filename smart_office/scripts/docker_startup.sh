#!/bin/bash
# Docker initialization script

echo "🐳 Starting Smart Office with Docker..."

# Create .env if not exists
if [ ! -f .env ]; then
    echo "⚠️  Creating .env from template..."
    cp .env.example .env
fi

# Build images
echo "📦 Building Docker images..."
docker-compose build

# Start services
echo "🚀 Starting services..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Run migrations
echo "🗄️  Running migrations..."
docker-compose exec web python manage.py migrate

# Create superuser
echo "👤 Creating admin user..."
docker-compose exec web python manage.py shell << 'END'
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@smartoffice.local', 'admin123')
    print("✅ Admin user created: admin / admin123")
else:
    print("✅ Admin user already exists")
END

echo ""
echo "✅ Smart Office is running!"
echo ""
echo "🌐 Access points:"
echo "   Django Admin: http://localhost:8000/admin/"
echo "   Flower UI: http://localhost:5555/"
echo "   API: http://localhost:8000/api/v1/"
echo ""
echo "📊 View logs:"
echo "   docker-compose logs -f web"
echo "   docker-compose logs -f celery"
echo ""
