# launcher

**What lives here:** The desktop app's own code. `get_a_job_desktop.py` is what the app runs; `desktop_paths.py` decides folders and finds Edge; `desktop_server.py` runs the server and picks a port; `app_window.py` opens the Edge window; `self_test.py` checks a build from the inside.

**Look here when:** The app does not start, opens twice, or does not stop when its window is closed.

**Does not belong here:** Server or website code; the launcher only starts them.
