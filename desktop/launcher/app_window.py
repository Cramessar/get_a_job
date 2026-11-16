"""Shows the app in its own window, and tells the owner things when there is no window to show them in."""
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

QUICK_EXIT = 5.0  # seconds; an Edge that hands the window to another process exits at once


def message(text: str, title: str = "Get a job") -> None:
    """A plain Windows message box. The desktop app has no console to print to."""
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.user32.MessageBoxW(None, text, title, 0x40)  # information icon, OK button
    else:
        print(f"{title}: {text}")


def window_command(edge: Path, url: str, profile: Path) -> list[str]:
    """Edge's app mode: a window with no address bar or tabs, using its own profile so the window
    belongs to this process and closing it ends the app."""
    return [str(edge), f"--app={url}", f"--user-data-dir={profile}", "--no-first-run",
            "--no-default-browser-check", "--window-size=1320,900"]


def show_until_closed(edge: Path | None, url: str, profile: Path) -> None:
    """Returns when the owner has finished with the app."""
    if edge is not None:
        started = time.monotonic()
        window = subprocess.Popen(window_command(edge, url, profile))
        window.wait()
        if time.monotonic() - started > QUICK_EXIT:
            return
    webbrowser.open(url)  # no Edge window to watch: use the default browser and a message to stop
    message("Get a job is open in your browser.\n\nKeep this message open while you use it. "
            "Press OK when you are finished to close the app.")
