#!/bin/bash

# Collaborative Dashboard - Local Development Setup Script

set -e

echo "🚀 Collaborative Dashboard - Setup Script"
echo "=========================================="

# Check prerequisites
echo "✓ Checking prerequisites..."

if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+"
    exit 1
fi

if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    exit 1
fi

echo "✓ All prerequisites found"

# Create .env files
echo ""
echo "📝 Creating environment files..."

if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo "✓ Created backend/.env"
else
    echo "⚠ backend/.env already exists"
fi

if [ ! -f "frontend/.env" ]; then
    cp frontend/.env.example frontend/.env
    echo "✓ Created frontend/.env"
else
    echo "⚠ frontend/.env already exists"
fi

# Start Docker services
echo ""
echo "🐳 Starting Docker services..."
docker-compose -f docker/docker-compose.yml up -d

echo "⏳ Waiting for services to be ready..."
sleep 10

# Setup backend
echo ""
echo "📦 Setting up backend..."
cd backend
npm install
npm run build
cd ..

echo "✓ Backend setup complete"

# Setup frontend
echo ""
echo "📦 Setting up frontend..."
cd frontend
npm install
cd ..

echo "✓ Frontend setup complete"

# Setup AI service
echo ""
echo "📦 Setting up AI service..."
cd ai-service
python3 -m venv venv
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    source venv/Scripts/activate
fi
pip install -r requirements.txt
deactivate
cd ..

echo "✓ AI service setup complete"

# Run migrations
echo ""
echo "🗄️ Running database migrations..."
cd backend
npm run build
node scripts/migrate.js
cd ..

echo "✓ Migrations complete"

# Summary
echo ""
echo "✅ Setup Complete!"
echo ""
echo "=========================================="
echo "Services are running:"
echo "  Frontend:    http://localhost:3000"
echo "  Backend API: http://localhost:5000"
echo "  AI Service:  http://localhost:8000"
echo "  PostgreSQL:  localhost:5432"
echo "  Redis:       localhost:6379"
echo ""
echo "Next steps:"
echo "  1. Open http://localhost:3000 in your browser"
echo "  2. Create an account via the signup page"
echo "  3. Create your first dashboard"
echo ""
echo "To stop services: docker-compose -f docker/docker-compose.yml down"
echo "To view logs:     docker-compose -f docker/docker-compose.yml logs -f"
echo "=========================================="
