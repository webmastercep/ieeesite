"""
WSGI config for ieee_cep project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ieee_cep.settings")

application = get_wsgi_application()

# On Vercel, ensure the ephemeral SQLite schema exists for each cold start.
if os.environ.get("VERCEL") == "1":
    from django.core.management import call_command

    call_command("migrate", interactive=False, run_syncdb=True, verbosity=0)
