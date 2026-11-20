# Known issues and limits

Found while building the first version (November 2026).

- **Résumé import requires review.** Local extraction recognizes common English section headings and dated
  work/education blocks. Unusual columns, undated jobs, unfamiliar titles, and scanned PDFs can leave fields
  missing or grouped incorrectly. Compare the extracted source text and edit before saving. Legacy DOC/RTF
  files can be saved as attachments, but importing their details requires PDF/DOCX/TXT/Markdown.

- **Opera is untested.** Attaching to a running browser works with Chromium. Opera should behave the same but nobody has run it.
- **`scripts/start.ps1` and `update.ps1` are untested.** They were written on Linux, where PowerShell was not available.
- **Custom dropdowns that are not text boxes are not seen.** Type-to-search dropdowns (Greenhouse) work. Button-style dropdowns and date pickers built from plain `div`s (Workday, some Ashby forms) are not listed in the results at all.
- **Repeating sections are not filled.** "Add another job" or "Add education" sections (Workday, iCIMS) are left for you. Work history and education are stored and ready for when adapters for those systems are added.
- **Rich text boxes are not seen.** Only real text boxes and text areas are read.
- **Lever attaches trigger an upload.** Lever reads a résumé as soon as it is attached, before you submit. That is the site's behaviour, not the app's.
- **A learned answer is keyed by the label alone.** A vague label such as "Other" or "Please explain", once learned, fills the same answer wherever that exact label appears. Delete such answers in the Answers tab.
- **The dropdown value shown is the saved wording**, not the wording of the choice that was picked ("Decline to answer" may have picked "Decline To Self Identify"). The page shows the real choice.
- **Company and role are read only on Greenhouse and Lever.** Elsewhere they stay empty until you type them in the tracker.
- **Site adapters were checked against one live posting each** (made-up data, nothing submitted) plus saved test pages. Other employers' forms on the same systems may differ.
- **The GitHub workflows have not run yet.** `ci.yml` and `publish.yml` were written but only run once pushed; the first run may need a fix.
- **Docker was tested on Linux only.** The image builds, starts healthy, fills a form, and keeps data across a kill and restart there. Docker Desktop on Windows has not been tried.
- **Docker: pasting into the browser window is clumsy.** Text copied on your computer has to go through the clipboard button in the panel at the left edge of the browser view. Typing works normally.
- **Docker: the browser view has no password.** It is published to this computer only (`127.0.0.1`), so other machines cannot reach it, but any program on this computer can.
- **Docker: Opera is not an option.** The container uses its own Chromium. Opera needs the non-Docker start.
- **The image is about 2 GB**, most of it the browser and its system libraries.
- **The app cannot check that a letter's Word file fits one page.** A 370-word test letter rendered to one page with the skill's layout. Open the file once before attaching it.
- **Only one writing skill is loaded at a time**, and the repository ships none: every person supplies their own.
- **Reading the posting from the browser tab copies all visible text on the page**, including menus and the application form. Lever's application page does not show the posting at all; paste it instead.
- **The "same person" check is by name.** The skill's embedded career profile is used when the Profile name matches it (same last name and first three letters of the first name), or when Profile has no name yet.
- **Scanned PDF résumés have no readable text.** The writer then gets no résumé evidence; use a Word file or a text-based PDF.

- **Private fields are not listed in the fill results.** Fields the app treats as private (passwords, codes, card and bank numbers, social security number, date of birth) are left out of the scan entirely, so they are not filled, learned or shown. Fill them on the page yourself.
- **A heading inside a PDF résumé is recognised by its wording only.** Word files mark headings and list bullets by style, so they read reliably. A PDF heading the reader does not know (a short line with none of the section names in `resume_sections.json`) stays inside the job above it; fix it on the review screen or add the wording to that file.
- **A current job with no dates on the résumé is imported with a blank start date.** The review screen warns about it; the date is never guessed.
- **An answer that differs from Profile stays with that one application.** If you want it everywhere, change it in Profile.
- **AI assistant connections were checked unevenly.** Claude Code was run for real and wrote a letter that passed the checks. The Claude and OpenAI key connections, Ollama and other servers were checked only against a local stand-in server, and Codex only against a stand-in command; its command-line options are from memory and may need correcting in `assistant_kinds.json`.
- **API keys are stored as plain text in the data folder.** Anyone with access to this computer's files, or a copy of the Docker volume, can read them. Do not share the data folder.
- **Command-line assistants do not work in Docker.** The container cannot reach Claude Code or Codex installed on your computer.
- **Ollama in Docker** is reached at `host.docker.internal`. Ollama must be listening for connections from outside itself (`OLLAMA_HOST=0.0.0.0`), which is not its default.
- **Small local models often fail the letter checks.** The app refuses a letter that is not valid for the skill after two tries, which is the right outcome but can be frustrating. Larger models do better.
- **The AI résumé reading keeps only exact wording.** If the assistant rewords a bullet or fixes a typo, that line is left out and counted in the note at the top of the review screen. Entries it reads have no "Compare with résumé text" panel; the full text is at the bottom of the screen.
- **A draft answer cannot be fully verified.** The app confirms the quotes the assistant cites and flags figures that are not in your saved information, but it cannot check every sentence. Read each draft before using it.
- **Drafts are for written questions only.** Dropdowns, yes/no questions and anything on the "only you know" list get no draft, which sometimes refuses a question the assistant could have answered. Edit `draft_rules.json` to loosen it.
- **Drafts have little to say about "why this company"** unless the job posting is saved for the application (Cover letters tab) and your own reasons are in a saved answer. The assistant is told not to invent motivations, and in testing it declined instead.
- **Both AI features were run for real through Claude Code only**, with a made-up résumé. Other assistants were not tried on them.
- **AI suggestions copy facts word for word only.** A value the page wants in another form is dropped: a date written "June 2019" when your profile says "2019-06", a phone number without its brackets where the form's own format differs, or years of experience that would have to be calculated. Those fields stay blank for you.
- **Repeated sections are suggested in order, unverified as a set.** Where a page repeats "Company" and "Title" for several jobs, each value must be in your information, but the app cannot confirm the assistant paired the right title with the right company. Check those rows.
- **Type-to-search dropdowns have no option list to check against**, so a suggestion for one is treated as a fact and must appear in your information word for word; the page may still not offer that choice, in which case the row is flagged when you accept.
- **Suggestions cover up to 80 blank fields per request** and were run for real through Claude Code only, on one test form.
- **A dropped suggestion leaves no trace.** If the assistant proposes something the app cannot tie to your information, the field simply stays blank; the app does not list what was rejected.
- **The Windows app was built and tested on Windows only by GitHub's machines.** The packaged app passed its self-test on Linux here; the Windows build, installer and installed copy are checked by the "Windows app" workflow on each pull request and release. Nobody has yet clicked through the installer and used the app window on a real PC.
- **"Windows protected your PC".** The installer is not code-signed, so Windows SmartScreen warns on first run until the download builds a reputation. Signing removes this but costs money each year.
- **The Windows app needs Microsoft Edge.** It is on every Windows 10 and 11 PC, but a PC where Edge was removed cannot fill applications; the app says so.
- **The Windows app has no automatic updates.** A newer version is installed by downloading and running the newer installer; saved data is kept.
- **Closing the app window closes the filling browser too**, mid-application or not.
- **The Windows app is Windows only.** Mac and Linux users use Docker for now.
- **The browser extension is not in the browser stores yet.** It is installed with "Load unpacked" in developer mode. A store listing (Chrome Web Store, Edge Add-ons) is the next step for people who are not developers.
- **Questions that appear after filling are not filled in the same pass.** Press "Fill this page" again.
- **The extension types the way a script does.** A few sites ignore values that were not typed by a real keyboard; those fields are flagged "Needs a look" when the page does not keep the value, but a site that accepts the value visually and drops it on submit cannot be detected.
- **The extension asks to read all websites.** It needs this to fill application forms embedded from another site (a company page with a Greenhouse form inside). It reads a page only when you press a button in its panel.
- **Opera has no side panel for Chrome extensions**, so there the extension opens as a popup, which closes when you click the page. Press the toolbar icon again to see the results.
- **In the extension, answers typed in the panel are saved only once the page accepted them.** An answer the page refused is flagged "Needs a look" and not saved.
- **The extension's AI suggestions use the fields on the page at that moment.** After moving to another page of a form, press "Fill this page" before asking for suggestions.
- **The extension looks for the app on ports 8765 to 8769.** The Windows app stays on those when it can; if all five are taken it uses another port, which must then be set in the panel's Settings.
- **The on-page card appears only on the job sites listed in `extension/worker/known_sites.js`**, and in a tab already filling an application. On any other site, use the Get a job icon in the toolbar.
- **"Mark as submitted?" is offered by wording** ("thank you for applying", "application received"). A confirmation page worded differently gets no prompt; mark it in the Applications tab instead.
- **After "Fill with Get a job" on the page, the side panel opens only where the browser allows it.** Otherwise click the Get a job icon to see the details.
- **The extension marks every page served from this computer** (`127.0.0.1` and `localhost`) with its version, so the app can tell it is installed. Other local development pages can see that mark too.
- **Typed answers are saved for fields the app left blank or flagged.** Changing a field the app filled is not saved, so a profile fact is never replaced from the page.
