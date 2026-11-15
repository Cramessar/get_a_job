# Design review — Paper & momentum

The first brand pass keeps the Get a job name and the existing application workflows, with warmer paper surfaces, an upward-arrow mark and clearer hierarchy. Positioning, voice and tokens are documented in [BRAND.md](../BRAND.md).

## Desktop

![Apply workspace in light mode](desktop-light.jpg)

## Mobile

390px viewport, dark mode; the first part of the page is shown.

![Apply workspace in dark mode on mobile](mobile-dark.jpg)

## Verification

- `npm ci --ignore-scripts --no-audit --no-fund` and `npm run build` succeeded with the existing lockfile. No dependencies were changed.
- All six routes plus the application field-results state were checked at 1280px and 390px in light and dark mode (28 combinations). No document-level horizontal overflow was observed. Desktop scrollbars can reduce the content viewport by 15px.
- The visual checks used an isolated frontend checkout with read-only fixtures generated from the real backend's TestClient and made-up data. The fixture server and review harness are not part of the shipped app.
- Checked the essentials link to Profile, dirty-profile save enablement, native required-URL validation, failed-open error recovery and keyboard skip-to-content focus.
- Existing backend suite: **59 passed, 6 setup errors**. All six errors were in `test_fill_pages.py`, where the required Chromium executable was missing. The browser download returned invalid archives in this environment. This does not verify live form filling.
- Docker was unavailable; container startup and the embedded browser view were not reverified. No backend, browser-control, matching or submission code was changed.
- No real application was opened or submitted, no real personal data was used, and no real Claude API request was made.

The onboarding desktop and mobile captures show the six-step setup with fictional test data.


## Embedded-browser file selection

Clicking an application site's Upload or Attach control now opens a file-selection panel above the embedded browser. The user can select a saved document or choose a file using the outer browser's native file picker.

![File-selection panel with fictional application](upload-desktop.jpg)

![Selected file confirmed by fictional application](upload-result.jpg)

The [mobile capture](upload-mobile.jpg) shows the same controls at 390px.

Verification on 2026-11-15:

- All 88 backend tests passed in CI, including real Chromium cases for dynamically created hidden inputs, saved documents, transient file payloads, iframe inputs, popup inputs, cancellation, navigation invalidation and preserving an already selected file on another fill pass.
- The frontend production build passed. The Docker image built and started with both application and noVNC endpoints responding.
- The interactive visual check exercised the production UI and upload endpoints against an isolated chooser stand-in and a fictional application. Saved-document selection, computer-file selection and cancellation worked. No real application or personal data was used.
- Checked the pending upload panel at 1280px and 390px in light and dark mode. Content widths matched viewport widths (1265px and 375px after scrollbars), with no horizontal overflow.
- Site-specific validation and remote upload completion remain visible on the application site; selecting a file is not reported as a submitted application.


## Automatic answer learning

Typing and selecting answers in the application browser now saves them without a prior fill pass or a manual save. The status panel shows the latest saved answer, its destination and a pause/resume control.

![Automatic saving status with fictional application](learning-status.jpg)

![Answers captured automatically, with their reuse context](learning-answers.jpg)

The [mobile capture](learning-mobile.jpg) shows saved answers at 390px in dark mode.

Verification on 2026-11-15:

- All **106 backend tests passed in CI**, including real Chromium coverage of typing before the first fill, reuse on a subsequent application, corrections, native and custom dropdowns, radio buttons, checkboxes, navigation, iframe/shadow/popup edits, immediate tab closure, application scopes and pause/resume. Existing file-upload tests also passed.
- The frontend production build passed. The Docker image built and started with the application and noVNC endpoints responding, including the Windows-line-ending startup check.
- The interactive check used the production frontend, persistence rules, status endpoints and capture script with fictional data. A local HTTP callback stood in for the Playwright binding in this visual harness; actual browser binding/injection behavior was covered by the Chromium tests in CI.
- Direct keyboard input and a native dropdown selection saved automatically. Profile facts and reusable answers went to their respective destinations. The UI showed five saves, pause/resume controls worked, and editing a role-specific answer preserved its application scope. Manual editor opening and cancellation also worked.
- Checked the application status panel and Saved answers page at 1280px and 390px in light and dark mode. Content width matched the viewport, allowing for scrollbars; no horizontal overflow was observed.
- No real application was submitted, no real personal data was used and no real Claude API request was made. Unlabelled or inaccessible custom controls may still need site-specific support. Matching saved answers are reused when the user presses **Fill this page**.
