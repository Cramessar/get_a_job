"""Settings come from environment variables, or from a ".env" file at the repo root."""
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
# The browser extension in extension/ always has this id: its manifest carries a fixed public key.
DEVELOPMENT_EXTENSION_ID = "haiocnjhbfidfkjeebmjinccgpbhkfop"


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    port: int
    headless: bool
    browser_path: str
    browser_cdp_url: str
    browser_channel: str  # an installed browser by name, such as "msedge"; used by the desktop app
    website_dir: Path  # the built website the server hands out
    extension_dir: Path  # the browser extension the app offers for download
    anthropic_api_key: str  # needed only for writing cover letters
    extension_ids: tuple[str, ...]  # browser extensions allowed to use the app (its own, as published and in development)
    letter_model: str
    browser_view_port: int | None  # set in the Docker container: where its browser screen is shown

    @property
    def database_path(self) -> Path:
        return self.data_dir / "get_a_job.sqlite3"

    @property
    def documents_dir(self) -> Path:
        return self.data_dir / "documents"

    @property
    def skills_dir(self) -> Path:
        return self.data_dir / "skills"

    @property
    def browser_profile_dir(self) -> Path:
        return self.data_dir / "browser-profile"


def read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"')
    return values


@lru_cache
def get_settings() -> Settings:
    values = {**read_env_file(REPO_ROOT / ".env"), **os.environ}
    return Settings(
        data_dir=Path(values.get("GAJ_DATA_DIR") or REPO_ROOT / "data"),
        port=int(values.get("GAJ_PORT") or 8765),
        headless=values.get("GAJ_HEADLESS", "") == "1",
        browser_path=values.get("GAJ_BROWSER_PATH", ""),
        browser_cdp_url=values.get("GAJ_BROWSER_CDP_URL", ""),
        browser_channel=values.get("GAJ_BROWSER_CHANNEL", ""),
        website_dir=Path(values.get("GAJ_WEBSITE_DIR") or REPO_ROOT / "frontend" / "dist"),
        extension_dir=Path(values.get("GAJ_EXTENSION_DIR") or REPO_ROOT / "extension"),
        anthropic_api_key=values.get("ANTHROPIC_API_KEY", ""),
        extension_ids=(DEVELOPMENT_EXTENSION_ID, *[i.strip() for i in values.get("GAJ_EXTENSION_IDS", "").split(",") if i.strip()]),
        letter_model=values.get("GAJ_LETTER_MODEL") or "claude-opus-5-5",
        browser_view_port=int(values["GAJ_BROWSER_VIEW_PORT"]) if values.get("GAJ_BROWSER_VIEW_PORT") else None,
    )
