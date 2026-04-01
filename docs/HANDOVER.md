
# IEEESite Handover

## Live topology
Public traffic:
- `ieee.cep.ac.in` -> Nginx TLS termination -> internal Traefik -> `ieee-site-live`

Live Docker stack on VPS:
- `/home/webadmin/docker-apps/ieee-live/docker-compose.yml`

Supporting services on VPS:
- `nginx.service`: public TLS and outer reverse proxy
- `watchtower-ghcr`: watches labeled containers for updated GHCR images

## Data locations
- SQLite database: mounted from the VPS into the container
- Media files: mounted from the VPS into the container
- Static files: built into the image and served by WhiteNoise

## Operational rules
- Do not delete or recreate the production SQLite database during deployments
- Treat media as persistent VPS data, not Git data
- Prefer image-based deployments through GHCR instead of editing running containers

## Deployment workflow
1. Push to `main`
2. Wait for GitHub Actions to pass
3. Confirm GHCR image updated
4. Let Watchtower roll the container, or manually pull and recreate if needed
5. Verify `https://ieee.cep.ac.in`

## Rollback notes
- Nginx backups live under `/home/webadmin/cutover-backups/`
- If a release is bad, pin the compose file to a known-good GHCR image tag and recreate the stack

## Current live container names
- `traefik-ieee`
- `ieee-site-live`
- `watchtower-ghcr`
