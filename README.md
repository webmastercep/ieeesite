# IEEE Site

Django application for the IEEE SB CE Poonjar website.

## Local Docker staging

```bash
docker compose -f docker-compose.staging.yml up -d --build
```

The staging container binds to `http://localhost:18001` and uses:
- a copied SQLite database for safety
- read-only media from the live site
- separate collected static output

## Notes

- Live production traffic is still served by the existing Nginx + Gunicorn setup.
- The Docker setup is intended to validate the containerized app before any Traefik cutover.
