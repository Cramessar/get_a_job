# extension

**What lives here:** The Get a job browser extension, for Chrome, Edge, Brave and Opera. It fills job applications
in the person's own browser, so their password manager, saved logins and "Sign in with Google" keep working.

**Look here when:** The extension cannot reach the app, does not fill a page, or its panel looks wrong.

**Does not belong here:** Deciding what goes in a field. The extension reads the page and types; the Get a job app
on the same computer decides every value, by the same rules as its own browser (`backend/jobs/extension_jobs.py`).

## How it works

1. The person opens an application in their own browser and signs in as usual.
2. They click the Get a job icon and press **Fill this page** in the side panel.
3. The extension reads the form in the tab (`page/page_scan.js`, the app's own form reader), and sends the fields
   to the app at `http://127.0.0.1:8765`.
4. The app returns what to put in each field. The extension types it in (`page/page_fill.js`), attaching saved
   documents to upload boxes, and reports what the page accepted.
5. The panel lists every field: filled, kept, left blank, or needs a look. A field left blank gets a box to answer it
   from the panel; answers typed on the page itself are saved with **Save what I typed on this page**. Either way
   the next application fills them.
6. With an AI assistant set up in the app, **Suggest answers with AI** asks it about the blank fields, and **Draft with
   AI** drafts one written answer into its box. The app checks each suggestion and draft exactly as on its Apply tab;
   nothing is typed until the person presses **Use it**, **Accept** or **Fill and save**, and an answer is saved only
   once the page accepted it.

The extension never submits a form, and talks to nothing but the app on this computer. The app answers only this
extension: its fixed id comes from the `key` in `manifest.json` (never change it).

## What it does on its own

- **On known job application sites** (the list is in `worker/known_sites.js`) it counts the form fields on the page
  and, when it sees a form, shows a small **Fill with Get a job** card in the corner. Nothing is read or sent until
  the person presses it.
- **In a tab that is filling an application**, it offers again on each next page, and on a page that reads like
  "thank you for applying" it offers to mark the application submitted.
- **After a fill**, answers the person types into the fields the app read are saved about a second after they leave
  the field (`page/page_watch.js`). Their own typing only: the extension's filling does not count.
- **It finds the app** on ports 8765 to 8769, the same ports the app keeps to (`desktop/launcher/desktop_server.py`).
- **On pages served from this computer** it marks the page so the app can tell it is installed (`page/app_presence.js`).

The card can be turned off in the panel's Settings.

## Installing it before it is in the stores

The app's Apply tab has a **Download the extension** button with these steps. Or from a copy of this repository:
`chrome://extensions` (or `edge://extensions`), turn on **Developer mode**, **Load unpacked**, choose this folder.
After downloading a newer version, press the reload arrow on the extension's card.

A copy published in a store gets a different id from the store. Add it to the app with
`GAJ_EXTENSION_IDS=<the store id>` in the app's `.env`, so the app trusts it.

## Changing it

- After changing `backend/ingestion/page_scan.js` or `frontend/src/theme/tokens.css`, run
  `python extension/sync_page_files.py`; a test fails until the copies match.
- Tests: from `backend/`, `python -m pytest ../extension/tests`. They load the extension into Chromium and fill the
  saved test forms through the real app server.
