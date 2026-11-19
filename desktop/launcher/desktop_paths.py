"""Where the installed app keeps things: its own files, the owner's data, and Microsoft Edge."""
import os
import sys
from pathlib import Path

APP_FOLDER = "GetAJob"


def bundle_dir() -> Path:
    """The folder holding the app's own files: inside the installed app, or the repository when run from source."""
    frozen = getattr(sys, "_MEIPASS", None)
    return Path(frozen) if frozen else Path(__file__).resolve().parents[2]


def data_dir(env=os.environ) -> Path:
    """The owner's saved data. In the user's own app-data folder, so it survives updates and uninstalling."""
    base = env.get("LOCALAPPDATA") or env.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(base) / APP_FOLDER


def edge_candidates(env=os.environ) -> list[Path]:
    places = [env.get("PROGRAMFILES(X86)"), env.get("PROGRAMFILES"), env.get("LOCALAPPDATA")]
    return [Path(place) / "Microsoft" / "Edge" / "Application" / "msedge.exe" for place in places if place]


def find_edge(env=os.environ) -> Path | None:
    return next((path for path in edge_candidates(env) if path.is_file()), None)


def prepare_environment(env=os.environ) -> Path:
    """Points the server at the bundled website, the owner's data folder and Edge. Anything already set wins,
    so a developer can still override each one. Returns the data folder."""
    folder = Path(env.get("GAJ_DATA_DIR") or data_dir(env) / "data")
    env.setdefault("GAJ_DATA_DIR", str(folder))
    website = bundle_dir() / "website"
    if not website.is_dir():  # run from source: the normal build folder
        website = bundle_dir() / "frontend" / "dist"
    env.setdefault("GAJ_WEBSITE_DIR", str(website))
    env.setdefault("GAJ_EXTENSION_DIR", str(bundle_dir() / "extension"))
    if not env.get("GAJ_BROWSER_PATH") and not env.get("GAJ_BROWSER_CDP_URL"):
        env.setdefault("GAJ_BROWSER_CHANNEL", "msedge")
    folder.mkdir(parents=True, exist_ok=True)
    if not getattr(sys, "frozen", False):  # run from source: the server's code is in backend/
        backend = str(bundle_dir() / "backend")
        if backend not in sys.path:
            sys.path.insert(0, backend)
    return folder
