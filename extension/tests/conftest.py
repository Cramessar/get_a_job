"""Runs the app's server and a page server for the test forms, and a Chromium with the extension loaded."""
import os
import sys
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXTENSION = ROOT / "extension"
for folder in (ROOT / "backend", ROOT / "desktop" / "launcher"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))


class QuietPages(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def pages():
    """The saved test forms from backend/tests/pages, served the way a job site would be."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietPages, directory=str(ROOT / "backend" / "tests" / "pages")))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(scope="session")
def app_server():
    """The real app server, with a throwaway data folder and a made-up person."""
    os.environ["GAJ_DATA_DIR"] = tempfile.mkdtemp(prefix="gaj-extension-test-")
    os.environ["GAJ_HEADLESS"] = "1"
    from config.settings import get_settings
    get_settings.cache_clear()
    from desktop_server import ServerThread, choose_port
    server = ServerThread(choose_port(0))
    assert server.start(), "the app server did not start"
    yield server.port
    server.stop()


@pytest.fixture(scope="session")
def browser_with_extension(app_server):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        where = {"executable_path": os.environ["GAJ_BROWSER_PATH"]} if os.environ.get("GAJ_BROWSER_PATH") else {"channel": "chromium"}
        context = playwright.chromium.launch_persistent_context(
            tempfile.mkdtemp(), headless=True, **where,
            args=[f"--disable-extensions-except={EXTENSION}", f"--load-extension={EXTENSION}"])
        worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
        worker.evaluate("port => chrome.storage.local.set({ port })", app_server)
        yield context, worker
        context.close()
