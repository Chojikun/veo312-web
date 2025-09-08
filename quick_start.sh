#!/bin/bash

# VEO 312 Quick Start Script
# This script helps you get started quickly with the VEO 312 application

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

echo "🚀 VEO 312 Quick Start"
echo "======================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"

# Install dependencies
print_status "Installing dependencies..."
pip install -r requirements.txt
print_success "Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_status "Creating .env file..."
    cp env_example.txt .env
    print_success ".env file created"
    print_warning "Please update .env with your actual credentials"
fi

# Run tests
print_status "Running application tests..."
python test_setup.py

echo ""
echo "🎉 Quick start completed!"
echo ""
echo "Next steps:"
echo "1. Update .env file with your credentials:"
echo "   - GCP_PROJECT_ID"
echo "   - GCP_BUCKET_NAME" 
echo "   - GOOGLE_APPLICATION_CREDENTIALS"
echo "   - VEO3_API_KEY"
echo ""
echo "2. Set up databases (PostgreSQL, MongoDB, Redis)"
echo ""
echo "3. Run migrations:"
echo "   python manage.py migrate"
echo ""
echo "4. Create superuser:"
echo "   python manage.py createsuperuser"
echo ""
echo "5. Start the development server:"
echo "   python manage.py runserver"
echo ""
echo "6. Start Celery worker (in another terminal):"
echo "   celery -A veo312 worker -l info"
echo ""
echo "7. Access the application at: http://localhost:8000"
echo ""
echo "For Docker deployment, run:"
echo "   docker-compose up --build"



