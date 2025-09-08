#!/bin/bash

# VEO 312 Deployment Script for Linux
# This script sets up the VEO 312 application on a Linux server

set -e

echo "🚀 Starting VEO 312 deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root for security reasons"
   exit 1
fi

# Detect Linux distribution
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$NAME
    VER=$VERSION_ID
else
    print_error "Cannot detect Linux distribution"
    exit 1
fi

print_status "Detected OS: $OS $VER"

# Update system packages
print_status "Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install system dependencies
print_status "Installing system dependencies..."
sudo apt install -y \
    python3.11 \
    python3.11-venv \
    python3.11-dev \
    postgresql \
    postgresql-contrib \
    mongodb \
    redis-server \
    nginx \
    git \
    curl \
    build-essential \
    libpq-dev \
    pkg-config \
    libssl-dev \
    libffi-dev \
    python3-pip

print_success "System dependencies installed"

# Start and enable services
print_status "Starting and enabling services..."
sudo systemctl start postgresql mongodb redis-server nginx
sudo systemctl enable postgresql mongodb redis-server nginx

print_success "Services started and enabled"

# Configure PostgreSQL
print_status "Configuring PostgreSQL..."
sudo -u postgres psql -c "CREATE DATABASE veo312_db;"
sudo -u postgres psql -c "CREATE USER veo312_user WITH PASSWORD 'veo312_password';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE veo312_db TO veo312_user;"
sudo -u postgres psql -c "ALTER USER veo312_user CREATEDB;"

print_success "PostgreSQL configured"

# Configure MongoDB
print_status "Configuring MongoDB..."
sudo systemctl start mongodb
sudo systemctl enable mongodb

print_success "MongoDB configured"

# Configure Redis
print_status "Configuring Redis..."
sudo systemctl start redis-server
sudo systemctl enable redis-server

print_success "Redis configured"

# Create application directory
APP_DIR="/opt/veo312"
print_status "Creating application directory: $APP_DIR"
sudo mkdir -p $APP_DIR
sudo chown $USER:$USER $APP_DIR

# Clone or copy application files
if [ -d "veo312" ]; then
    print_status "Copying application files..."
    cp -r veo312/* $APP_DIR/
else
    print_warning "Application files not found in current directory"
    print_status "Please ensure the application files are in the current directory"
    exit 1
fi

cd $APP_DIR

# Create virtual environment
print_status "Creating Python virtual environment..."
python3.11 -m venv venv
source venv/bin/activate

# Install Python dependencies
print_status "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

print_success "Python dependencies installed"

# Create environment file
print_status "Creating environment configuration..."
cat > .env << EOF
# Django Settings
SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,$(hostname -I | awk '{print $1}')

# Database Settings
POSTGRES_DB=veo312_db
POSTGRES_USER=veo312_user
POSTGRES_PASSWORD=veo312_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# MongoDB Settings
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DB=veo312_mongo

# Redis Settings
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Google Cloud Platform Settings (Update these with your values)
GCP_PROJECT_ID=your-gcp-project-id
GCP_BUCKET_NAME=your-gcp-bucket-name
GOOGLE_APPLICATION_CREDENTIALS=/opt/veo312/gcp-key.json

# VEO 3 API Settings (Update these with your values)
VEO3_API_KEY=your-veo3-api-key
VEO3_API_URL=https://api.veo3.com/v1
EOF

print_success "Environment configuration created"

# Run Django migrations
print_status "Running Django migrations..."
python manage.py migrate

# Create superuser
print_status "Creating Django superuser..."
echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@example.com', 'admin123')" | python manage.py shell

print_success "Django superuser created (username: admin, password: admin123)"

# Collect static files
print_status "Collecting static files..."
python manage.py collectstatic --noinput

print_success "Static files collected"

# Create systemd service files
print_status "Creating systemd service files..."

# Django service
sudo tee /etc/systemd/system/veo312.service > /dev/null << EOF
[Unit]
Description=VEO 312 Django Application
After=network.target postgresql.service mongodb.service redis.service

[Service]
Type=notify
User=$USER
Group=$USER
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
ExecStart=$APP_DIR/venv/bin/gunicorn --bind 0.0.0.0:8000 veo312.wsgi:application
ExecReload=/bin/kill -s HUP \$MAINPID
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# Celery service
sudo tee /etc/systemd/system/veo312-celery.service > /dev/null << EOF
[Unit]
Description=VEO 312 Celery Worker
After=network.target redis.service

[Service]
Type=notify
User=$USER
Group=$USER
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
ExecStart=$APP_DIR/venv/bin/celery -A veo312 worker -l info
ExecReload=/bin/kill -s HUP \$MAINPID
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

print_success "Systemd service files created"

# Configure Nginx
print_status "Configuring Nginx..."
sudo tee /etc/nginx/sites-available/veo312 > /dev/null << EOF
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    location /static/ {
        alias $APP_DIR/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias $APP_DIR/media/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
EOF

# Enable the site
sudo ln -sf /etc/nginx/sites-available/veo312 /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
sudo nginx -t

print_success "Nginx configured"

# Reload systemd and start services
print_status "Starting services..."
sudo systemctl daemon-reload
sudo systemctl start veo312
sudo systemctl start veo312-celery
sudo systemctl enable veo312
sudo systemctl enable veo312-celery
sudo systemctl reload nginx

print_success "Services started"

# Check service status
print_status "Checking service status..."
sudo systemctl status veo312 --no-pager -l
sudo systemctl status veo312-celery --no-pager -l

# Display deployment information
print_success "🎉 VEO 312 deployment completed successfully!"
echo ""
echo "📋 Deployment Summary:"
echo "======================"
echo "Application URL: http://$(hostname -I | awk '{print $1}')"
echo "Admin Panel: http://$(hostname -I | awk '{print $1}')/admin"
echo "Username: admin"
echo "Password: admin123"
echo ""
echo "📁 Application Directory: $APP_DIR"
echo "🔧 Configuration File: $APP_DIR/.env"
echo ""
echo "⚠️  Important Next Steps:"
echo "1. Update the .env file with your GCP and VEO 3 API credentials"
echo "2. Place your GCP service account key at: $APP_DIR/gcp-key.json"
echo "3. Restart services after updating configuration:"
echo "   sudo systemctl restart veo312 veo312-celery"
echo ""
echo "🔍 Useful Commands:"
echo "sudo systemctl status veo312"
echo "sudo systemctl status veo312-celery"
echo "sudo journalctl -u veo312 -f"
echo "sudo journalctl -u veo312-celery -f"
echo ""
echo "📚 For more information, see the README.md file"



