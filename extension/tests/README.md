# tests

**What lives here:** Tests that load the extension into a real Chromium and fill the saved test forms from `backend/tests/pages/` through the real app server, with a made-up person. Run from `backend/`: `python -m pytest ../extension/tests`.

**Look here when:** Checking the extension still fills the test forms.

**Does not belong here:** Tests of the app's own decisions; those are in `backend/tests/`.
