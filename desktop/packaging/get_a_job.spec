# PyInstaller recipe for the Windows desktop app. Run from the repository root, after "npm run build" in frontend/:
#   pyinstaller desktop/packaging/get_a_job.spec --noconfirm
# Produces dist/GetAJob/ (a folder, not one big file: it starts faster and trips antivirus less often).
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).resolve().parents[1]
BACKEND = ROOT / "backend"
WEBSITE = ROOT / "frontend" / "dist"
if not (WEBSITE / "index.html").exists():
    raise SystemExit("Build the website first: npm ci && npm run build in frontend/")

# The server reads these files next to its own code (wordings, page scripts, assistant kinds).
datas = [(str(path), str(path.parent.relative_to(BACKEND))) for path in BACKEND.rglob("*")
         if path.is_file() and path.suffix in (".json", ".js")
         and not {"tests", "__pycache__"} & set(path.relative_to(BACKEND).parts)]
datas.append((str(WEBSITE), "website"))
for part in ("manifest.json", "README.md", "page", "worker", "panel", "icons"):  # the browser extension, for download
    source = ROOT / "extension" / part
    datas.append((str(source), "extension" if source.is_file() else f"extension/{part}"))
for package in ("tzdata", "docx", "jsonschema_specifications"):  # data files these libraries load at run time
    datas += collect_data_files(package)

# Server modules are imported by name at run time, so list them explicitly.
hidden = collect_submodules("uvicorn") + ["multipart", "python_multipart"]
for folder in ("api", "config", "database", "filling", "ingestion", "jobs", "letters", "matching",
               "models", "normalization", "routes", "formatting"):
    hidden += collect_submodules(folder)

analysis = Analysis([str(ROOT / "desktop" / "launcher" / "get_a_job_desktop.py")],
                    pathex=[str(BACKEND), str(ROOT / "desktop" / "launcher")],
                    datas=datas, hiddenimports=hidden, excludes=["tkinter", "pytest"])
program = PYZ(analysis.pure)
executable = EXE(program, analysis.scripts, [], exclude_binaries=True, name="GetAJob",
                 icon=str(ROOT / "desktop" / "packaging" / "app.ico"), console=False)
COLLECT(executable, analysis.binaries, analysis.datas, name="GetAJob")
