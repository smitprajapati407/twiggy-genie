"""
ASGI config for config project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django_app = get_asgi_application()          # must run first: it loads Django

from django.conf import settings                                     # noqa: E402
from django.contrib.staticfiles.handlers import ASGIStaticFilesHandler  # noqa: E402
from mcp_server.asgi import build_application                        # noqa: E402

if settings.DEBUG:
    django_app = ASGIStaticFilesHandler(django_app)   # admin CSS while developing

application = build_application(django_app)