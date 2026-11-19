"""The extension acting on its own as pages load: the on-page card, saving as you type, the thank-you prompt,
finding the app, and marking the app's page. Real Chromium, real app server, made-up people only."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from test_extension_fill import FILL, call_app, open_tab, saved_profile  # noqa: F401  (the same made-up person)

GREENHOUSE = "https://job-boards.greenhouse.io/acme/jobs/1"


def card(page):
    return page.locator("#get-a-job-offer .card")


def test_a_job_site_form_is_offered_and_filled_from_the_card(browser_with_extension):
    context, worker = browser_with_extension
    page, _ = open_tab(context, worker, GREENHOUSE)
    card(page).get_by_text("Application form found").wait_for()
    card(page).get_by_role("button", name="Fill with Get a job").click()
    card(page).get_by_text("Filled").wait_for(timeout=30000)
    assert page.input_value("#first_name") == "Ada"
    assert page.evaluate("window.submitted") is False
    page.close()


def test_an_ordinary_page_gets_no_card(browser_with_extension, pages):
    context, worker = browser_with_extension
    page, _ = open_tab(context, worker, f"{pages}/generic_form.html")
    page.wait_for_timeout(1500)
    assert card(page).count() == 0
    page.close()


def test_the_next_page_and_the_thank_you_page_of_an_application_are_offered(browser_with_extension, pages, app_server):
    context, worker = browser_with_extension
    page, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    application = worker.evaluate(FILL, tab_id)
    page.goto(f"{pages}/greenhouse_like.html")  # the same tab moves on to another page of the form
    card(page).get_by_text("Next page?").wait_for()
    page.goto(f"{pages}/thank_you.html")
    card(page).get_by_role("button", name="Mark as submitted").click()
    card(page).get_by_text("Marked as submitted").wait_for()
    saved = next(a for a in call_app(app_server, "/api/applications")["applications"] if a["id"] == application["id"])
    assert saved["status"] == "submitted"
    page.close()


def test_answers_typed_on_the_page_are_saved_as_you_go(browser_with_extension, pages, app_server):
    context, worker = browser_with_extension
    page, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    worker.evaluate(FILL, tab_id)
    page.fill("#why", "Typed straight into the form.")
    page.press("#why", "Tab")  # leaving the field is when a person has finished typing
    for _ in range(40):
        if any(a["answer"] == "Typed straight into the form." for a in call_app(app_server, "/api/answers")):
            break
        time.sleep(0.25)
    else:
        pytest.fail("the typed answer was not saved")
    page.close()


def test_the_offer_can_be_turned_off(browser_with_extension):
    context, worker = browser_with_extension
    worker.evaluate("() => chrome.storage.local.set({ offerOnPage: false })")
    try:
        page, _ = open_tab(context, worker, GREENHOUSE)
        page.wait_for_timeout(1500)
        assert card(page).count() == 0
        page.close()
    finally:
        worker.evaluate("() => chrome.storage.local.set({ offerOnPage: true })")


def test_the_apps_own_page_can_tell_the_extension_is_installed(browser_with_extension, pages):
    context, worker = browser_with_extension
    page, _ = open_tab(context, worker, f"{pages}/generic_form.html")  # any page served from this computer
    version = worker.evaluate("() => chrome.runtime.getManifest().version")
    assert page.evaluate("document.documentElement.dataset.gajExtension") == version
    page.close()


class FakeApp(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"app": "get-a-job", "private_fields": [], "assistant": None}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def test_the_app_is_found_without_a_port_setting(browser_with_extension, app_server):
    from desktop_server import APP_PORTS, port_is_free
    free = next((port for port in APP_PORTS if port_is_free(port)), None)
    if free is None:
        pytest.skip("every port the extension looks at is in use on this machine")
    stand_in = ThreadingHTTPServer(("127.0.0.1", free), FakeApp)
    threading.Thread(target=stand_in.serve_forever, daemon=True).start()
    _, worker = browser_with_extension
    try:
        worker.evaluate("() => chrome.storage.local.remove('port')")
        status = worker.evaluate("() => self.gaj.appStatus()")
        assert status["running"] and status["address"].endswith(f":{free}")
    finally:
        worker.evaluate("port => chrome.storage.local.set({ port })", app_server)
        stand_in.shutdown()
