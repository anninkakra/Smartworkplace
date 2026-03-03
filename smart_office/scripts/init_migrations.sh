#!/bin/bash
# Initialize Django migrations

echo "🗄️  Initializing Django migrations..."

if [ ! -d "apps/accounts/migrations" ]; then
    mkdir -p apps/accounts/migrations
    touch apps/accounts/migrations/__init__.py
fi

if [ ! -d "apps/hr/migrations" ]; then
    mkdir -p apps/hr/migrations
    touch apps/hr/migrations/__init__.py
fi

if [ ! -d "apps/documents/migrations" ]; then
    mkdir -p apps/documents/migrations
    touch apps/documents/migrations/__init__.py
fi

# Create initial migrations
python manage.py makemigrations accounts
python manage.py makemigrations hr
python manage.py makemigrations documents

# Apply migrations
python manage.py migrate

echo "✅ Migrations initialized and applied!"
