"""
ASGI config for veo312 project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'veo312.settings')

application = get_asgi_application()


