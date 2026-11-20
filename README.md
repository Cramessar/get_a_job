# Get a job

**Less paperwork. More possibility.**

A local app that fills out job applications from information you load once. It opens the application in a
browser window it controls, fills what your profile and saved answers cover, and shows you what it did with
every field. It never presses Submit, and everything you save stays on this computer.

## Download for Windows

**[Download the latest Get a job for Windows](https://github.com/Cramessar/get_a_job/releases/latest)**: under
**Assets**, choose `GetAJob-Setup-….exe`, open it, and follow the installer. No other software is needed: it uses
the Microsoft Edge that comes with Windows 10 and 11. Open **Get a job** from the Start menu; closing its window
closes the app.

Windows may show **"Windows protected your PC"** the first time, because the installer is not yet signed by a
known publisher. Choose **More info**, then **Run anyway**. Your data stays on your computer, in
`%LOCALAPPDATA%\GetAJob`, and is kept if you uninstall. How it works: [desktop/README.md](desktop/README.md).

## Fill applications in your own browser (browser extension)

The **Get a job extension** fills applications in the browser you already use (Chrome, Edge, Brave or Opera), so
your password manager, saved logins and "Sign in with Google" all work. The Get a job app (installed or in Docker)
must be running on the same computer: it keeps your profile and decides what goes in each field; the extension
reads the page and types it in. It never submits. With an AI assistant set up in the app, the side panel also suggests
answers for blank fields and drafts written answers; you accept each one before anything is typed.

Until it is published in the browser stores, install it from the app: open **Apply** (or the **Your own browser** step
of Getting started), press **Download the extension**, unzip it, then in `chrome://extensions` (Edge:
`edge://extensions`) turn on **Developer mode**, press **Load unpacked** and choose the unzipped folder. The app then
shows "Extension added to this browser".

Once added, it works on its own: on known job sites it offers **Fill with Get a job** as soon as the form appears,
offers again on each next page of the form, saves answers you type yourself as you go, and on the site's
"thank you for applying" page offers to mark the application submitted in your tracker.

More in [extension/README.md](extension/README.md).

## Run it with Docker (for developers, and on Mac or Linux)

You need only [Docker Desktop](https://www.docker.com/products/docker-desktop/), installed and running.

1. Get this folder: on GitHub press **Code**, then **Download ZIP**, and unzip it. (Or `git clone` it.)
2. Open a terminal in the unzipped folder (on Windows: open the folder, then type `powershell` in the address bar).
3. Run:

```powershell
docker compose up -d
```

The first start builds the app on your computer and takes a few minutes; later starts take seconds.

Open `http://localhost:8765`. The browser the app drives runs inside the container; its window appears on the
Apply tab once you open an application, and you click inside it to sign in, pass robot checks and press Submit.

**Uploading a résumé in that browser:** its file picker runs in Docker and cannot see your computer's folders.
Click the site's Upload/Attach button, then use the file-selection panel above the embedded browser to choose
a saved document or a file from your computer (up to 15 MB). Your choice goes only to that upload control;
it may upload to the site immediately, but it never submits the application. Verify the site's attachment
confirmation. Direct computer uploads are not added to Documents automatically.

You can also mark a résumé **In use** in Documents and press **Fill this page** for recognized résumé fields.
If an old native file picker is already open, cancel it first. Cancelled, navigated-away, or stale upload
requests cannot attach a file; an already-selected file is kept.

- **Your data** (profile, answers, files, the browser's logins) lives in a Docker volume on your own computer and
  survives updates. `docker compose down` keeps it; `docker compose down -v` deletes it for good.
- **Update:** download the newer folder (or `git pull`), then run `docker compose up -d` again. It rebuilds what changed and keeps your data.
- **Ports taken?** Put `GAJ_PORT=...` or `GAJ_VIEW_PORT=...` in a file named `.env` beside `docker-compose.yml`.
- **This computer only.** The app and its browser screen answer only on this computer (`localhost`), never to
  other devices on your network: they hold your profile, résumé and logged-in browser.
- **Skip the build** (optional): GitHub publishes a ready-made image on every merge to `main`. Once that package
  is public, `docker compose -f docker-compose.yml -f docker-compose.image.yml up -d` downloads it instead of
  building. The image holds only the app, never anyone's data.

## Start it without Docker (Windows)

```powershell
scripts\start.ps1
```

The first run installs what it needs; after that it starts in a few seconds and opens `http://127.0.0.1:8765`.
You need Python 3.12+ and Node.js 22+. The home page opens **Getting started** to prepare your profile.

By default the app uses its own Chromium window, which remembers your logins. To use Opera instead, see
`.env.example`. Attaching to Opera has not been tested yet; attaching to Chromium has.

## Getting started

The app opens a six-step setup: résumé, contact details, work and education, application preferences,
reusable answers, and a review of what is saved. Save each step and return later; progress lives with your
profile and survives restarts. Steps may be skipped, including voluntary disclosures.

Upload a PDF, DOCX, TXT, or Markdown résumé to prefill an editable review with contact details, employers,
job titles, dates, responsibilities, and education. **Save to profile** imports the reviewed details without
overwriting existing values. Repeat imports recognize the original entries even after you correct a title.
The same import is available in Documents, including for résumés you uploaded earlier.

Import runs locally without an API key. It recognizes common section headings and dated job layouts;
check every result against the extracted text. Scanned PDFs, unusual layouts, and undated entries may need
manual entry. A year-only date remains a year; work eligibility and personal disclosures are never inferred.

## Cover letters

The **Cover letters** tab writes a letter for one job posting. It needs three things:

1. **A writing skill**: a JSON file (format `cover_letter_workflow_config`) with your writing rules and, if you
   choose, your career evidence. Upload it on the tab. It is stored in your data folder, never in this repository.
2. **A résumé** marked "In use" in Documents (`.docx`, `.pdf` or `.txt`), so the writer has current evidence.
3. **An AI assistant** set up in the **AI assistant** tab (see below).

Writing sends the posting, your notes, the résumé's text and the skill's career evidence to the assistant in use (nowhere, if that is Ollama on your own computer). The app
checks the reply against the skill's own rules, and refuses a letter that cites evidence you did not supply.
You can edit the letter, then make a Word file that is attached to cover letter boxes for that one application.

## AI assistant (optional)

The **AI assistant** tab connects the app to a language model. The rest of the app works without one. With one in use it:

- **Writes cover letters** (Cover letters tab).
- **Reads a résumé again** when the built-in reader misread its layout (the button on the résumé review screen). Only details found word for word in the résumé are kept.
- **Suggests answers for the blank fields** on the Apply tab ("Suggest answers ... with AI"). One request covers every field the built-in rules left blank. A suggestion is kept only if it can be tied to your saved information, and nothing is typed into the page until you accept it, one at a time or all the word-for-word ones together. Accepted answers are saved, so the built-in rules fill them next time without the assistant.
- **Drafts written answers** on the Apply tab ("Draft with AI"). A draft goes into the answer box for you to read and edit; nothing is filled until you press "Fill and save". Questions only you can answer (salary, dates, work authorization, personal details) get no draft.
 Set up any of these in the tab, press "Test connection", then "Use this one":

| Assistant | What it needs | Notes |
|---|---|---|
| Claude (Anthropic) | An API key | Paid per use. |
| OpenAI | An API key | Paid per use. |
| Ollama | Ollama running on your computer with a model downloaded | Free and private. Slower; small models fail the letter checks more often. |
| Another service or local server | Its address, and a key if it needs one | Anything that speaks the OpenAI chat format: LM Studio, OpenRouter, Groq and others. |
| Claude Code, Codex | The command-line tool installed and signed in | No API key. **Not available in the Docker version**, which cannot reach tools on your computer. |

API keys are saved in your data folder on this computer and are never shown again or sent anywhere except to the
service they belong to. A Claude key in `.env` (`ANTHROPIC_API_KEY`) still works.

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
| The Windows app or its installer misbehaves | `desktop/` |
| The browser extension does not fill a page, or cannot reach the app | `extension/` (and `backend/routes/extension_routes.py`) |
| A field on the page is not listed, or its label is read wrong | `backend/ingestion/` |
| A label should fill from the profile but does not; a dropdown choice is not recognised | `backend/normalization/alias_maps/` (data files, no code) |
| A field got the wrong value, or was filled when it should not have been | `backend/matching/` |
| The value was right but the page did not take it | `backend/filling/` |
| A cover letter is refused, or the wrong evidence is sent to the writer | `backend/letters/` |
| An AI assistant cannot be reached or rejects the key | `backend/api/` (one file per kind of connection) |
| The wrong assistant is used, or its defaults are wrong | `backend/jobs/assistant_jobs.py` and `backend/config/assistant_kinds.json` |
| The letter's Word file looks wrong | `backend/formatting/` |
| One application system (Greenhouse, Lever) misbehaves | `backend/filling/site_adapters/` |
| A fill stops halfway or forgets what you typed | `backend/jobs/` |
| Saved data is missing or will not save | `backend/database/` |
| The website cannot get data from the server | `backend/routes/` and `frontend/src/api/` |
| A tab shows the wrong thing | `frontend/src/pages/<Tab>/` |
| Colors, fonts, spacing | `frontend/src/theme/` |
| A setting | `backend/config/` and `.env.example` |

Code only imports "upstream" along this chain:
`api` / `ingestion` → `normalization` → `database` → `matching` → `filling` / `letters` → `formatting` → `jobs` → `routes`.

## Checking a change

- Backend: `python -m pytest` in `backend/` (install `requirements-dev.txt` and run `playwright install chromium` first).
- Frontend: `npm ci && npm run build` in `frontend/`, and confirm it prints "built in".
- Docker: `docker compose up -d --build`, open the Apply tab, and fill `backend/tests/pages/generic_form.html`.
- GitHub Actions runs all three on every pull request, and publishes the image on every merge to `main`.


## Brand and design

The first brand direction pairs warm paper surfaces, charcoal ink and a vermilion next-move mark with clear application guidance. See [the brand guide](docs/BRAND.md) for positioning, voice, palette and accessibility principles.

### Answers that improve the next application

Type, paste, choose a dropdown option, or change a checkbox in the application window. The app now
remembers those edits automatically, even before the first fill and when you move to another page.
The **Learning as you go** panel shows the latest saved answer and lets you pause saving.

- Common personal details update **Profile**, so known label variants can reuse them.
- Other responses appear in **Saved answers** with their origin and reuse context. Corrections update
  the saved answer. Editing a saved response preserves its context.
- Employer/role-specific questions and repeated history fields stay with the current application.
  Existing saved answers are preserved. Similar wording remains a suggestion, never a guessed fill.
- **Fill this page** reuses matching answers and leaves populated fields alone. **Save answers now**
  flushes pending edits if needed; you do not need to click it routinely.
- Passwords, verification codes and other recognised secret controls are excluded. Files are handled
  by the upload panel. Untouched page defaults and values filled by the app are not automatically learned.

The recorder supports ordinary inputs, textareas, native choices, common searchable/button dropdowns,
open shadow roots, application frames and popup tabs. A site with an unlabelled or inaccessible custom
control may still need a site adapter. Clearing a field does not delete a previously saved answer;
use Profile or Saved answers to remove stored information. All saved information remains in local data.
