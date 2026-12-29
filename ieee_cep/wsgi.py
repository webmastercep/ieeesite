"""
WSGI config for ieee_cep project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ieee_cep.settings")

application = get_wsgi_application()
app = application

# On Vercel with ephemeral SQLite, ensure the schema and recovered data exist on each cold start.
if os.environ.get("VERCEL") == "1":
    from django.conf import settings
    from django.core.management import call_command

    if settings.DATABASES["default"]["ENGINE"] == "django.db.backends.sqlite3":
        call_command("migrate", interactive=False, run_syncdb=True, verbosity=0)
        from web.models import Event, GeneralBody

        if not Event.objects.exists() and not GeneralBody.objects.exists():
            try:
                call_command("loaddata", "wayback_recovered", verbosity=0)
            except Exception:
                pass
