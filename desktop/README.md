# desktop

**What lives here:** The Windows desktop app: a launcher (`launcher/`) that starts Get a job and shows it in its own
window, the recipe that packages it with Python into a folder (`packaging/get_a_job.spec`), and the installer script
(`packaging/get_a_job.iss`). Its tests are in `tests/`.

**Look here when:** The installed app does not start, its window does not appear, or the installer misbehaves.

**Does not belong here:** The app itself. The launcher only starts the server in `backend/` and shows the website in
`frontend/`; anything the app does once it is open belongs there.

## How the installed app works

- **Opening it** starts the app's server on this computer (port 8765, or another free one), then opens the app in
  a Microsoft Edge window with no address bar. **Closing that window stops the app.** Opening it again while it is
  running just shows the window again.
- **Filling applications** happens in a second Edge window, with its own profile so the person's own Edge
  bookmarks and logins are untouched. Every Windows 10 and 11 PC has Edge, so no browser is downloaded.
- **Saved data** lives in `%LOCALAPPDATA%\GetAJob\data`, separate from the app, so updates and uninstalling keep it.
  The log, for when something goes wrong, is `%LOCALAPPDATA%\GetAJob\logs\desktop.log`.
- **The app is installed** for the current user only, in `%LOCALAPPDATA%\Programs\Get a job`, so no administrator
  password is needed. Uninstall it from Windows Settings, Apps.

## Making a release

1. On GitHub, open **Releases**, then **Draft a new release**.
2. Create a tag such as `v0.1.0`, write what changed, and press **Publish release**.
3. The **Windows app** workflow builds the installer, checks it, and attaches `GetAJob-Setup-0.1.0.exe` to the
   release within about fifteen minutes. The README's download link always points at the newest release.

Every pull request that touches the app also builds the installer and keeps it as a downloadable artifact on that
workflow run, so a change can be tried before it is released.

## Building it yourself on Windows

You need Python 3.13 and Node.js 22, and [Inno Setup 6](https://jrsoftware.org/isinfo.php) for the installer.
From the repository root:

```powershell
cd frontend; npm ci; npm run build; cd ..
pip install -r backend\requirements.txt -r desktop\packaging\requirements.txt
pyinstaller desktop\packaging\get_a_job.spec --noconfirm
dist\GetAJob\GetAJob.exe --self-test self-test.txt
& "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" /DAppVersion=0.1.0 desktop\packaging\get_a_job.iss
```

The installer is written to `dist\GetAJob-Setup-0.1.0.exe`. `--self-test` uses a made-up person and a throwaway
data folder; it never touches anyone's saved data.
