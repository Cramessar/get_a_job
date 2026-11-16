import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for folder in (ROOT / "desktop" / "launcher", ROOT / "backend"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
