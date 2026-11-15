import pytest

from config.settings import get_settings


@pytest.fixture(autouse=True)
def temporary_data_folder(tmp_path, monkeypatch):
    """Every test gets its own empty data folder, so no test can touch real saved data."""
    monkeypatch.setenv("GAJ_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("GAJ_HEADLESS", "1")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def preinstalled_browser(monkeypatch):
    """Some machines ship one shared Chromium instead of the one Playwright downloads."""
    import os
    shared = "/opt/pw-browsers/chromium"
    if os.path.exists(shared) and "GAJ_BROWSER_PATH" not in os.environ:
        monkeypatch.setenv("GAJ_BROWSER_PATH", shared)
        get_settings.cache_clear()
