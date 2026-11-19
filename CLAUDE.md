# Get a job: working rules for Claude

A local app that fills job applications from the owner's saved profile. Start with [README.md](README.md).
The structure follows the `sprkt-code-structure` skill. The look follows [docs/BRAND.md](docs/BRAND.md) ("Paper & momentum"), not the SPRKT Sumi design system.

## Rules that always hold

- **Never submit.** No code may click a submit button or send a form. The owner submits.
- **Missing is not filled.** A field with no saved value stays blank and is reported. Never guess a value,
  and never fill from a merely similar question: similar answers are suggestions only.
- **Never overwrite.** A field that already has a value is kept.
- **Private data stays local.** Nothing in `data/` is committed. The server answers only `127.0.0.1`.
  Never read password fields. No personal details in tests or test pages; use made-up people.
- **The repository is going public.** Never commit a real résumé, a real writing skill, an API key, or anyone's
  name, phone, email or employer. Tests use the made-up people in `backend/tests/skill_sample.py`.
- **Letters invent nothing.** A reply is shown only after it passes the skill's response schema and cites only
  evidence that was supplied. A skill's embedded career profile is never sent for a different person.
- **Tests never call a real AI service.** They replace `claude_api.ask_claude`, or use the stand-in server and
  stand-in command in `backend/tests/test_assistant.py`.
- **API keys are write-only.** A saved key is never returned by any endpoint, logged, or put in an error message.
- **Commands are fixed.** The command-line assistants run only the commands in `backend/config/assistant_kinds.json`,
  with the prompt on standard input. Nothing typed in the website may become part of a command.
- **AI output is a proposal, checked before it is shown.** A résumé reading keeps only what is found in the résumé's
  text (`resume_ai_ingest.grounded`). A draft answer is checked against the evidence (`answer_draft.checked_draft`),
  goes into the answer box only, and is never typed into the page or saved without the owner pressing a button.
  Suggestions for blank fields (`fill_proposals.checked_proposals`) are kept only when tied to the owner's
  information: a fact word for word, a choice from the page's own options with a confirmed quote. The owner
  accepts them; "accept all" never includes written answers, stray figures, or choices only the owner can confirm.
  Questions listed in `alias_maps/draft_rules.json` are never drafted.
- **All AI calls go through `assistant_jobs.ask`.** A feature never calls one provider directly.
- **Watching a page never replaces a profile fact.** Automatic learning may fill an empty fact; a different value
  stays with that one application. Voluntary disclosures reach Profile only when the owner types them in the app.
- **The browser extension only reads and types.** Every decision about what goes in a field is made by the app
  (`jobs/extension_jobs.py`, using the same `plan_field` rules). The form reader has one source,
  `backend/ingestion/page_scan.js`; run `python extension/sync_page_files.py` after changing it or `tokens.css`.
  The app answers only its own extension: never allow other `chrome-extension://` origins in `local_only.py`.
  Never change the `key` in `extension/manifest.json`; the app trusts the id it produces.
- **The extension offers; it never fills by itself.** The on-page card fills only when pressed. The app's ports
  (8765 to 8769) are listed twice, in `desktop/launcher/desktop_server.py` and `extension/worker/app_client.js`;
  change both together.
- **Wordings are data.** New label wordings and choice synonyms go in `backend/normalization/alias_maps/`, not in code.
- **A new application system** is one new file in `backend/filling/site_adapters/`, a line in `detect_site.py`,
  and a saved test page that mirrors the real markup.
- Files stay under 200 lines (300 at most). Every folder has a README. No `utils`, `helpers`, `misc`, `common`, `shared`, `lib`.
- Frontend: tokens only (no inline hex colors or font sizes); components never call `fetch`; a new tab is a new `pages/<Tab>/` folder.
- Never mix a refactor, a restyle and a behavior change in one commit. A bug fix comes with a test that fails without it.

## Checking a change

- `python -m pytest` in `backend/`. `test_fill_pages.py` drives a real browser against `tests/pages/`.
- `npm ci && npm run build` in `frontend/`; confirm "built in".
- Anything visible: check at 1280px and 390px wide, light and dark. Nothing may scroll sideways.
- Docker: the image is one container (app, browser, virtual screen). Ports are published to `127.0.0.1` only; never widen that. `docker compose up` builds from the checkout by default, so anyone can run it without registry access; `docker-compose.image.yml` opts in to the published image. Build and fill a test page before saying it works.
- Windows app: `python -m pytest ../desktop/tests` from `backend/`. The packaged build is checked only by its
  `--self-test` in the "Windows app" workflow; a change to how the server finds its files or starts its browser
  must keep that self-test passing. Never change the installer's AppId.
- Browser extension: `python -m pytest ../extension/tests` from `backend/` (loads it into Chromium against `tests/pages/`).
- Checking against a live application site: made-up data only, no résumé saved, never submit.
