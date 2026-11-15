# Get a job

A local app that fills out job applications from information you load once. It opens the application in a
browser window it controls, fills what your profile and saved answers cover, and shows you what it did with
every field. It never presses Submit, and everything you save stays on this computer.

## Run it with Docker (the easy way to share it)

You need only Docker Desktop. Save [docker-compose.yml](docker-compose.yml) into an empty folder, then in that folder:

```powershell
docker compose up -d
```

Open `http://localhost:8765`. The browser the app drives runs inside the container; its window appears on the
Fill tab once you open an application, and you click inside it to sign in, pass robot checks and press Submit.

- **Your data** (profile, answers, files, the browser's logins) lives in a Docker volume on your own computer and
  survives updates. `docker compose down` keeps it; `docker compose down -v` deletes it for good.
- **Update:** run `docker compose up -d` again; it pulls the newest image first.
- **Ports taken?** Put `GAJ_PORT=...` or `GAJ_VIEW_PORT=...` in a file named `.env` beside `docker-compose.yml`.
- **Before the first image is published**, or to try a change, build from a checkout of this repo instead:

```powershell
docker compose -f docker-compose.yml -f docker-compose.build.yml up -d --build
```

The image is published by GitHub on every merge to `main`. While the repository is private, so is the image:
each person needs access to it and a `docker login ghcr.io` first, or the package can be made public in GitHub.
The image holds only the app, never anyone's data.

## Start it without Docker (Windows)

```powershell
scripts\start.ps1
```

The first run installs what it needs; after that it starts in a few seconds and opens `http://127.0.0.1:8765`.
You need Python 3.12+ and Node.js 22+. Then: fill in **Profile**, add a résumé in **Documents**, and paste an
application address into **Fill**.

By default the app uses its own Chromium window, which remembers your logins. To use Opera instead, see
`.env.example`. Attaching to Opera has not been tested yet; attaching to Chromium has.

## What the fill results mean

| Result | Meaning |
|---|---|
| Filled | The app put a saved value in. |
| Kept as it was | The field already had a value, so the app left it alone. |
| Left blank | Nothing is saved for it. The app never makes a value up. |
| Needs a look | The app had something but could not be sure: no choice matched, or only a similar question is saved. |

More terms are in [docs/GLOSSARY.md](docs/GLOSSARY.md). Known limits are in [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md).

## Where do I look?

| If this is wrong... | Look in |
|---|---|
| The browser will not open or attach | `backend/api/` |
| The container starts but the browser window does not show | `deploy/` and `Dockerfile` |
| A field on the page is not listed, or its label is read wrong | `backend/ingestion/` |
| A label should fill from the profile but does not; a dropdown choice is not recognised | `backend/normalization/alias_maps/` (data files, no code) |
| A field got the wrong value, or was filled when it should not have been | `backend/matching/` |
| The value was right but the page did not take it | `backend/filling/` |
| One application system (Greenhouse, Lever) misbehaves | `backend/filling/site_adapters/` |
| A fill stops halfway or forgets what you typed | `backend/jobs/` |
| Saved data is missing or will not save | `backend/database/` |
| The website cannot get data from the server | `backend/routes/` and `frontend/src/api/` |
| A tab shows the wrong thing | `frontend/src/pages/<Tab>/` |
| Colors, fonts, spacing | `frontend/src/theme/` |
| A setting | `backend/config/` and `.env.example` |

Code only imports "upstream" along this chain:
`api` / `ingestion` → `normalization` → `database` → `matching` → `filling` → `jobs` → `routes`.

## Checking a change

- Backend: `python -m pytest` in `backend/` (install `requirements-dev.txt` and run `playwright install chromium` first).
- Frontend: `npm ci && npm run build` in `frontend/`, and confirm it prints "built in".
- Docker: build with the `docker-compose.build.yml` override, open the Fill tab, and fill `backend/tests/pages/generic_form.html`.
- GitHub Actions runs all three on every pull request, and publishes the image on every merge to `main`.
