# Get a job

A local app that fills out job applications from information you load once. It opens the application in a
browser window it controls, fills what your profile and saved answers cover, and shows you what it did with
every field. It never presses Submit, and everything you save stays on this computer.

## Start it (Windows)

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
