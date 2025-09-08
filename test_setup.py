#!/usr/bin/env python3
"""
Test script to verify VEO 312 application setup
"""

import os
import sys
import django
from pathlib import Path

def test_django_setup():
    """Test Django configuration and setup"""
    print("🔍 Testing Django setup...")
    
    # Add the project directory to Python path
    project_dir = Path(__file__).parent
    sys.path.insert(0, str(project_dir))
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'veo312.settings')
    
    try:
        django.setup()
        print("✅ Django setup successful")
        return True
    except Exception as e:
        print(f"❌ Django setup failed: {e}")
        return False

def test_database_connections():
    """Test database connections"""
    print("🔍 Testing database connections...")
    
    from django.db import connections
    from django.core.exceptions import ImproperlyConfigured
    
    databases = ['default']  # PostgreSQL
    results = {}
    
    for db_name in databases:
        try:
            connection = connections[db_name]
            connection.ensure_connection()
            print(f"✅ {db_name} database connection successful")
            results[db_name] = True
        except Exception as e:
            print(f"❌ {db_name} database connection failed: {e}")
            results[db_name] = False
    
    return all(results.values())

def test_models():
    """Test model imports and basic functionality"""
    print("🔍 Testing models...")
    
    try:
        from apps.video_creation.models import VideoProject, VideoGenerationLog
        print("✅ Models imported successfully")
        
        # Test model creation (without saving)
        project = VideoProject(
            title="Test Project",
            prompt_text="Test prompt",
            status="pending"
        )
        print("✅ Model instantiation successful")
        return True
    except Exception as e:
        print(f"❌ Model test failed: {e}")
        return False

def test_services():
    """Test service imports"""
    print("🔍 Testing services...")
    
    try:
        from apps.video_creation.services import Veo3Service, GCPStorageService, VertexAIService
        print("✅ Services imported successfully")
        
        # Test service instantiation
        veo3_service = Veo3Service()
        gcp_service = GCPStorageService()
        vertex_service = VertexAIService()
        print("✅ Service instantiation successful")
        return True
    except Exception as e:
        print(f"❌ Service test failed: {e}")
        return False

def test_celery():
    """Test Celery configuration"""
    print("🔍 Testing Celery configuration...")
    
    try:
        from veo312.celery import app as celery_app
        print("✅ Celery app imported successfully")
        
        # Test task discovery
        registered_tasks = list(celery_app.tasks.keys())
        if 'apps.video_creation.tasks.generate_video_task' in registered_tasks:
            print("✅ Celery tasks discovered successfully")
            return True
        else:
            print("❌ Celery tasks not found")
            return False
    except Exception as e:
        print(f"❌ Celery test failed: {e}")
        return False

def test_templates():
    """Test template files exist"""
    print("🔍 Testing template files...")
    
    template_files = [
        'templates/base/base.html',
        'templates/dashboard/dashboard.html',
        'templates/video_creation/create_video.html',
        'templates/video_creation/projects.html',
        'templates/video_creation/project_detail.html'
    ]
    
    missing_templates = []
    for template in template_files:
        template_path = Path(__file__).parent / template
        if template_path.exists():
            print(f"✅ {template} exists")
        else:
            print(f"❌ {template} missing")
            missing_templates.append(template)
    
    return len(missing_templates) == 0

def test_requirements():
    """Test required packages are installed"""
    print("🔍 Testing required packages...")
    
    required_packages = [
        'django',
        'psycopg2',
        'pymongo',
        'redis',
        'google-cloud-storage',
        'google-cloud-aiplatform',
        'celery',
        'Pillow',
        'python-decouple'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
            missing_packages.append(package)
    
    return len(missing_packages) == 0

def test_environment():
    """Test environment configuration"""
    print("🔍 Testing environment configuration...")
    
    from django.conf import settings
    
    # Check critical settings
    critical_settings = [
        'SECRET_KEY',
        'DEBUG',
        'DATABASES',
        'INSTALLED_APPS',
        'STATIC_URL',
        'MEDIA_URL'
    ]
    
    missing_settings = []
    for setting in critical_settings:
        if hasattr(settings, setting):
            print(f"✅ {setting} configured")
        else:
            print(f"❌ {setting} not configured")
            missing_settings.append(setting)
    
    return len(missing_settings) == 0

def main():
    """Run all tests"""
    print("🚀 Starting VEO 312 Application Tests")
    print("=" * 50)
    
    tests = [
        ("Django Setup", test_django_setup),
        ("Environment Config", test_environment),
        ("Required Packages", test_requirements),
        ("Database Connections", test_database_connections),
        ("Models", test_models),
        ("Services", test_services),
        ("Celery", test_celery),
        ("Templates", test_templates),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<20} {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Application is ready to run.")
        print("\nNext steps:")
        print("1. Set up your .env file with proper credentials")
        print("2. Run: python manage.py migrate")
        print("3. Run: python manage.py createsuperuser")
        print("4. Run: python manage.py runserver")
        print("5. Start Celery worker: celery -A veo312 worker -l info")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())



