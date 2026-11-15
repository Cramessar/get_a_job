# Known issues and limits

Found while building the first version (November 2026).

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
- **No automated run on GitHub yet.** Tests are run by hand.
