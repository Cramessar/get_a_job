# packaging

**What lives here:** `get_a_job.spec` (PyInstaller: bundles Python, the server and the website into one folder), `get_a_job.iss` (Inno Setup: turns that folder into a Setup.exe), `app.ico` (the icon, made from the brand mark) and the pinned tool versions.

**Look here when:** A data file is missing from the installed app, or the installer, shortcuts or uninstaller are wrong.

**Does not belong here:** Code. Never change the installer's AppId: Windows uses it to recognise an update.
