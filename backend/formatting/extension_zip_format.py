"""Packs the browser extension into a zip a person can unzip and load with "Load unpacked"."""
import io
import zipfile

from config.settings import get_settings

LOADED = ("manifest.json", "README.md", "page", "worker", "panel", "icons")  # only what the browser uses
TOP = "get-a-job-extension"


def extension_zip() -> bytes:
    folder = get_settings().extension_dir
    if not (folder / "manifest.json").exists():
        raise FileNotFoundError("The browser extension is not included in this copy of the app.")
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in LOADED:
            path = folder / name
            files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else []
            for file in files:
                if file.suffix != ".py" and "__pycache__" not in file.parts:
                    archive.write(file, f"{TOP}/{file.relative_to(folder).as_posix()}")
    return out.getvalue()
