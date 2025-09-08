"""
WSGI config for veo312 project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'veo312.settings')

application = get_wsgi_application()


