"""The extension, loaded into a real Chromium, filling the saved test forms through the real app server.
Made-up people only. Nothing here touches a real job site."""
import json
import urllib.request

import pytest

from config.settings import DEVELOPMENT_EXTENSION_ID

FILL = "id => self.gaj.fillTab(id)"
LEARN = "id => self.gaj.learnTab(id)"


def call_app(port, path, body=None, method=None):
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                     data=None if body is None else json.dumps(body).encode(),
                                     headers={"content-type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request) as response:
        return json.loads(response.read())


@pytest.fixture(scope="module", autouse=True)
def saved_profile(app_server):
    call_app(app_server, "/api/profile/facts", {
        "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com", "city": "Austin", "state": "TX",
        "country": "United States", "work_authorized": "Yes", "needs_sponsorship": "No", "gender": "Decline to answer",
        "linkedin": "https://linkedin.com/in/example-ada", "github": "https://github.com/example-ada"}, "PUT")
    call_app(app_server, "/api/answers", {"question": "Which tools have you used?", "answer": "Excel; SQL"})
    boundary = "gaj"
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"kind\"\r\n\r\nresume\r\n--{boundary}\r\n"
            "Content-Disposition: form-data; name=\"file\"; filename=\"ada.pdf\"\r\nContent-Type: application/pdf\r\n\r\n%PDF-1.4 ada\r\n"
            f"--{boundary}--\r\n").encode()
    request = urllib.request.Request(f"http://127.0.0.1:{app_server}/api/documents", data=body,
                                     headers={"content-type": f"multipart/form-data; boundary={boundary}"})
    urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request).read()


SITES = {"https://job-boards.greenhouse.io/acme/jobs/1": "greenhouse_like.html", "https://jobs.lever.co/acme/123/apply": "lever_like.html"}


def open_tab(context, worker, url):
    """Greenhouse and Lever copies are served at their real-looking addresses, so the app applies its site rules."""
    if url in SITES:
        from pathlib import Path
        body = (Path(__file__).resolve().parents[2] / "backend" / "tests" / "pages" / SITES[url]).read_text(encoding="utf8")
        context.route(url, lambda route, _request: route.fulfill(body=body, content_type="text/html; charset=utf-8"))
    page = context.new_page()
    page.goto(url)
    # The newest tab with this address: a page an earlier failed test left open must not be picked.
    tab_id = worker.evaluate("async url => Math.max(...(await chrome.tabs.query({ url })).map((tab) => tab.id))", url)
    return page, tab_id


def statuses(application):
    return {row["label"]: row["status"] for row in application["report"]}


def test_the_extension_has_the_id_the_app_trusts(browser_with_extension):
    _, worker = browser_with_extension
    assert worker.url.startswith(f"chrome-extension://{DEVELOPMENT_EXTENSION_ID}/")


def test_a_generic_form_is_filled_in_the_page(browser_with_extension, pages):
    context, worker = browser_with_extension
    page, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    result = worker.evaluate(FILL, tab_id)
    assert page.input_value("#fn") == "Ada" and page.input_value('[name="ln"]') == "Lovelace"
    assert page.input_value("#pre") == "Already Here" and statuses(result)["City"] == "kept"
    assert page.is_checked('[name="auth"][value="1"]') and page.input_value("#ctry") == "US"
    assert page.is_checked('[name="tools"][value="b"]') and not page.is_checked('[name="tools"][value="c"]')
    assert page.evaluate("document.getElementById('cv').files[0].name") == "ada.pdf"
    assert page.evaluate("document.getElementById('shadow-host').shadowRoot.getElementById('gh').value") == "https://github.com/example-ada"
    assert page.frames[1].input_value("#li") == "https://linkedin.com/in/example-ada"  # a form inside a frame
    assert "Password" not in statuses(result) and page.evaluate("window.submitted") is False
    assert result["resume_filename"] == "ada.pdf"
    page.close()


def test_greenhouse_dropdowns_and_lever_location_are_chosen(browser_with_extension, pages):
    context, worker = browser_with_extension
    page, tab_id = open_tab(context, worker, "https://job-boards.greenhouse.io/acme/jobs/1")
    worker.evaluate(FILL, tab_id)
    shown = "el => el.closest('.select__control').querySelector('.select__single-value')?.textContent"
    assert page.eval_on_selector("#question_2", shown) == "No"
    assert page.eval_on_selector("#question_3", shown) == "United States"
    assert page.eval_on_selector("#gender", shown) == "Decline To Self Identify"
    page.close()
    page, tab_id = open_tab(context, worker, "https://jobs.lever.co/acme/123/apply")
    result = worker.evaluate(FILL, tab_id)
    assert page.input_value('[name="name"]') == "Ada Lovelace" and result["site"] == "Lever"
    assert page.input_value("#location-input") == "Austin, TX, USA" and "Austin" in page.input_value("#selected-location")
    assert page.is_checked('[name="cards[a][field1]"][value="No"]') and statuses(result)["Current location"] == "filled"
    page.close()


def test_what_the_owner_types_is_saved_for_next_time(browser_with_extension, pages, app_server):
    context, worker = browser_with_extension
    page, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    worker.evaluate(FILL, tab_id)
    page.fill("#fav", "SUMIFS")
    learned = worker.evaluate(LEARN, tab_id)
    assert learned["learned"] == 1
    saved = {a["question"]: a["answer"] for a in call_app(app_server, "/api/answers")}
    assert saved["What is your favourite spreadsheet function?"] == "SUMIFS"
    page.close()
    page, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    worker.evaluate(FILL, tab_id)
    assert page.input_value("#fav") == "SUMIFS"  # filled from what was learned
    page.close()


def test_problems_are_told_plainly(browser_with_extension):
    context, worker = browser_with_extension
    with pytest.raises(Exception, match="Press “Fill this page” first"):
        worker.evaluate(LEARN, 999999)
    page = context.new_page()
    page.goto("about:blank")
    tab_id = worker.evaluate("async () => (await chrome.tabs.query({ active: true, lastFocusedWindow: true }))[0].id")
    with pytest.raises(Exception, match="Open a job application in this tab first"):
        worker.evaluate(FILL, tab_id)
    page.close()


def test_the_side_panel_fills_the_tab_beside_it_and_lists_the_results(browser_with_extension, pages):
    context, worker = browser_with_extension
    form, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    panel = context.new_page()
    panel.set_viewport_size({"width": 380, "height": 900})
    panel.goto(f"chrome-extension://{DEVELOPMENT_EXTENSION_ID}/panel/sidepanel.html?tab={tab_id}")
    panel.get_by_text("Connected to the app").wait_for()
    panel.get_by_role("button", name="Fill this page").click()
    panel.locator("#results-title").filter(has_text="left for you").wait_for()
    assert form.input_value("#fn") == "Ada"
    rows = panel.locator("#rows li").all_inner_texts()
    assert any(row.startswith("Phone number") and "Left blank" in row for row in rows)
    assert panel.evaluate("document.documentElement.scrollWidth <= window.innerWidth")  # nothing scrolls sideways
    panel.close()
    form.close()


def test_the_page_scripts_match_the_apps_copies():
    from pathlib import Path
    import importlib.util
    spec = importlib.util.spec_from_file_location("sync", Path(__file__).resolve().parents[1] / "sync_page_files.py")
    sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync)
    for path, content in sync.expected().items():
        assert path.read_text(encoding="utf8") == content, f"{path.name} is out of date: run python extension/sync_page_files.py"
