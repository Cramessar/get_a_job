# deploy

**What lives here:** `container_start.sh`, which starts the virtual screen, the page that shows it, and the app inside the Docker container. The image itself is described by `Dockerfile` and run by `docker-compose.yml` at the repo root.

**Look here when:** The container starts but the browser window does not show, or the app does not come up.

**Does not belong here:** App code, or anything with personal data.
