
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

## Important environment variables
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_SERVE_MEDIA`
- `DJANGO_MEDIA_ROOT`
- `DJANGO_STATIC_ROOT`
- `DB_ENGINE`
- `DB_NAME`

## Handover starting points
- Read `docs/HANDOVER.md`
- Check GitHub Actions status for the last `main` deployment
- On the VPS, inspect `/home/webadmin/docker-apps/ieee-live/docker-compose.yml`
