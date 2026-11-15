# deploy

**What lives here:** `container_start.sh`, which starts the virtual screen, the page that shows it, and the app inside the Docker container. The image itself is described by `Dockerfile` and run by `docker-compose.yml` at the repo root.

**Look here when:** The container starts but the browser window does not show, or the app does not come up.

**Does not belong here:** App code, or anything with personal data.

## Container cannot execute its startup script

`exec /app/deploy/container_start.sh: no such file or directory` can occur even when the file is present.
A Windows checkout can give the script CRLF line endings; Linux then reads its interpreter as `/bin/sh\r`.
The repository forces LF for shell scripts, and the Dockerfile also normalizes the copied entrypoint and
checks its shell syntax. CI deliberately builds from a CRLF copy and waits for a healthy container.

After updating a local checkout, rebuild and recreate the container; restarting the old image does not
change the script inside it:

```powershell
docker compose -f docker-compose.yml -f docker-compose.build.yml up -d --build --force-recreate app
```

To use the published image instead, select only the base Compose file so a local build override is excluded:

```powershell
docker compose -f docker-compose.yml up -d --pull always --force-recreate app
```

Both commands reuse the existing named data volume. Do not use `down -v` for this repair.
If the error persists, inspect the image and the script without invoking the failing startup command:

```powershell
docker inspect get-a-job --format '{{.Config.Image}}'
docker compose -f docker-compose.yml run --rm --no-deps --entrypoint /bin/sh app -c 'ls -l /app/deploy/container_start.sh; head -n 1 /app/deploy/container_start.sh | od -An -tx1'
```

A carriage return is byte `0d`; a normal LF-only shebang ends with `68 0a`. If the file is absent, check for
an image override or a bind mount masking `/app`, and pull or rebuild the intended image.
