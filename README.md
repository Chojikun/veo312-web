# VEO 312 - AI Video Creation Platform

A comprehensive Django-based web application for creating AI-generated videos using VEO 3 API, integrated with Google Cloud Platform services.

## Features

- **AI Video Generation**: Create videos using VEO 3 API with text prompts and optional reference images
- **Google Cloud Integration**: Seamless integration with GCP services including Cloud Storage and Vertex AI
- **Modern UI**: Bootstrap-based responsive dashboard with intuitive user interface
- **Multi-Database Support**: PostgreSQL, MongoDB, and Redis for different data needs
- **Async Processing**: Celery-based background task processing for video generation
- **Real-time Updates**: Live status updates for video generation progress

## Technology Stack

### Frontend
- HTML5, CSS3, JavaScript
- Bootstrap 5.3.0
- Bootstrap Icons
- jQuery

### Backend
- Python 3.11
- Django 4.2.7
- Celery 5.3.4

### Databases
- PostgreSQL (Primary database)
- MongoDB (Document storage)
- Redis (Caching and task queue)

### Cloud Services
- Google Cloud Platform (GCP)
- GCP Cloud Storage
- Google Vertex AI
- VEO 3 API

## Installation

### Prerequisites

- Python 3.11+
- PostgreSQL
- MongoDB
- Redis
- Docker and Docker Compose (optional)

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd veo312
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   # Edit .env with your configuration
   ```

5. **Set up databases**
   ```bash
   # Start PostgreSQL, MongoDB, and Redis services
   # Update .env with your database credentials
   ```

6. **Run migrations**
   ```bash
   python manage.py migrate
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Start the development server**
   ```bash
   python manage.py runserver
   ```

9. **Start Celery worker (in another terminal)**
   ```bash
   celery -A veo312 worker -l info
   ```

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Access the application**
   - Web application: http://localhost:8000
   - Admin panel: http://localhost:8000/admin

## Configuration

### Environment Variables

Create a `.env` file based on `env_example.txt`:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Settings
POSTGRES_DB=veo312_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-postgres-password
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

# Google Cloud Platform Settings
GCP_PROJECT_ID=your-gcp-project-id
GCP_BUCKET_NAME=your-gcp-bucket-name
GOOGLE_APPLICATION_CREDENTIALS=path/to/your/service-account-key.json

# VEO 3 API Settings
VEO3_API_KEY=your-veo3-api-key
VEO3_API_URL=https://api.veo3.com/v1
```

### Google Cloud Setup

1. **Create a GCP project**
2. **Enable required APIs**:
   - Cloud Storage API
   - Vertex AI API
3. **Create a service account** and download the JSON key
4. **Create a Cloud Storage bucket** for video storage
5. **Set up authentication** using the service account key

### VEO 3 API Setup

1. **Sign up for VEO 3 API access**
2. **Get your API key** from the VEO 3 dashboard
3. **Configure the API URL** (if different from default)

## Usage

### Creating Videos

1. **Access the dashboard** at http://localhost:8000
2. **Click "Create Video"** to start a new project
3. **Fill in the form**:
   - Project title and description
   - AI prompt (detailed description of desired video)
   - Optional reference image
   - Video settings (duration, quality)
4. **Submit the form** to start video generation
5. **Monitor progress** in the project detail page

### Dashboard Features

- **Video Creation**: Main interface for creating new videos
- **Tutorials**: Links to YouTube tutorials for learning
- **Project Management**: View and manage your video projects
- **Real-time Status**: Live updates on video generation progress

## API Endpoints

- `GET /` - Dashboard
- `GET /video/create/` - Video creation form
- `POST /video/create/submit/` - Submit video creation
- `GET /video/projects/` - List user projects
- `GET /video/project/<id>/` - Project detail view
- `GET /video/api/status/<id>/` - Get project status (JSON)

## Project Structure

```
veo312/
├── apps/
│   ├── dashboard/          # Dashboard app
│   └── video_creation/     # Video creation app
├── templates/             # HTML templates
├── static/               # Static files
├── media/                # Media uploads
├── veo312/               # Django project settings
├── requirements.txt      # Python dependencies
├── Dockerfile           # Docker configuration
├── docker-compose.yml   # Docker Compose setup
└── README.md           # This file
```

## Development

### Running Tests
```bash
python manage.py test
```

### Code Style
```bash
# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

### Database Migrations
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

## Deployment

### Production Deployment

1. **Set up production environment variables**
2. **Configure production database**
3. **Set up GCP production resources**
4. **Deploy using Docker or traditional server setup**
5. **Configure reverse proxy (nginx)**
6. **Set up SSL certificates**
7. **Configure monitoring and logging**

### Linux Server Deployment

1. **Install system dependencies**
   ```bash
   sudo apt update
   sudo apt install python3.11 python3.11-venv postgresql mongodb redis-server nginx
   ```

2. **Set up application**
   ```bash
   git clone <repository-url>
   cd veo312
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure services**
   ```bash
   # Configure PostgreSQL, MongoDB, Redis
   # Set up systemd services for Django and Celery
   # Configure nginx reverse proxy
   ```

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check database service status
   - Verify connection credentials in `.env`
   - Ensure databases are running

2. **VEO 3 API Errors**
   - Verify API key is correct
   - Check API endpoint URL
   - Ensure sufficient API credits

3. **GCP Integration Issues**
   - Verify service account permissions
   - Check GCP project configuration
   - Ensure APIs are enabled

4. **Celery Task Issues**
   - Check Redis connection
   - Verify Celery worker is running
   - Check task logs for errors

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the troubleshooting section

## Roadmap

- [ ] User authentication and authorization
- [ ] Video editing capabilities
- [ ] Batch video processing
- [ ] Advanced AI prompt suggestions
- [ ] Video analytics and metrics
- [ ] API rate limiting and quotas
- [ ] Multi-language support
- [ ] Mobile app integration



