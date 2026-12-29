
# IEEESite

Dockerized deployment for the IEEE SB CE Poonjar website.

## Repository layout
- `web/`: Django application logic
- `templates/`: Django templates for the public site
- `.github/workflows/ci.yml`: test and image publish pipeline
- `docker-compose.staging.yml`: safe staging stack
- `docker-compose.prod.yml`: production-oriented GHCR deployment example
- `docs/HANDOVER.md`: operator handover notes and live topology

## Production flow
1. Push to `main`
2. GitHub Actions runs Django smoke tests
3. On success, Actions publishes `ghcr.io/webmastercep/ieeesite:latest`
4. The VPS runs the published image via Docker
5. Watchtower pulls updated images and recreates labeled containers

## Runtime notes
- The app uses SQLite for production data on this VPS
- The database file and media directory are mounted from the VPS into the container
- Static files are collected into the image and served by WhiteNoise
- `DJANGO_SERVE_MEDIA=true` enables direct `/media/` serving from the app

## Vercel deployment
This repository is configured for Vercel's native Django preset (Python 3.12 via `.python-version`, `vercel.json`, `ieee_cep/wsgi.py`, and automatic `collectstatic` into `staticfiles/`).

1. Import the repository into Vercel (Framework Preset: **Django**, auto-detected from `manage.py`).
2. Configure environment variables in **Project Settings -> Environment Variables** (see `.env.example`):
   - `DJANGO_SECRET_KEY`: strong random secret key (required for production)
   - `DJANGO_DEBUG`: `False`
   - `DATABASE_URL` (or `POSTGRES_URL`): PostgreSQL connection string for persistent data (e.g. Neon, Supabase, or Vercel Marketplace Postgres)
   - `DJANGO_ALLOWED_HOSTS` / `DJANGO_CSRF_TRUSTED_ORIGINS`: add your custom domain if attached (`*.vercel.app` domains are allowed automatically)
3. Deploy — Vercel installs `requirements.txt`, collects static assets into `staticfiles/`, and serves the WSGI app from `ieee_cep/wsgi.py`.

> **Persistence note:** Without `DATABASE_URL`, Vercel deployments fall back to an ephemeral SQLite database in `/tmp` (auto-migrated on cold start) and ephemeral `/tmp` media storage. For persistent admin content and uploads, connect a managed PostgreSQL database and external media storage.

## Important environment variables
- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CSRF_TRUSTED_ORIGINS`
- `DATABASE_URL` / `POSTGRES_URL`
- `DJANGO_SERVE_MEDIA`
- `DJANGO_MEDIA_ROOT`
- `DJANGO_STATIC_ROOT`
- `DB_ENGINE`
- `DB_NAME`

## Handover starting points
- Read `docs/HANDOVER.md`
- Check GitHub Actions status for the last `main` deployment
- On the VPS, inspect `/home/webadmin/docker-apps/ieee-live/docker-compose.yml`
