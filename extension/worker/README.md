# worker

**What lives here:** The extension's background worker. `background.js` opens the side panel and answers it; `tab_actions.js` reads, fills and learns on one tab; `ai_actions.js` asks the app for suggestions and drafts and types the person's own answers; `app_client.js` is the only code that talks to the Get a job app on this computer.

`page_events.js` decides when to show the on-page card, and handles its buttons and the typing watcher; `known_sites.js` lists the job application sites.

**Look here when:** The panel says the app is not running, or a fill never finishes.

**Does not belong here:** Anything shown to the person; that is in `panel/`.
