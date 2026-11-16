"""AI suggestions, drafts and the owner's own answers through the extension, in a real Chromium.
The AI is a stand-in patched into the app server running in this test process. Made-up people only."""
import json

import pytest

from config.settings import DEVELOPMENT_EXTENSION_ID
from test_extension_fill import call_app, open_tab, saved_profile  # noqa: F401  (the same made-up person)

PROPOSALS = {"Phone number": ("(512) 555-0100", ["(512) 555-0100"]),
             "Are you willing to relocate?": ("No", ["Open to moving for work"])}
DRAFT = {"answer": "I enjoy building reporting that helps a team decide faster.", "based_on": ["Open to moving for work"], "missing": ""}


@pytest.fixture
def stand_in_ai(monkeypatch, app_server):
    """Makes Claude the assistant in use, with a stand-in that answers from the fields it is shown."""
    from api import claude_api
    from config.settings import get_settings
    before = call_app(app_server, "/api/profile")
    known_answers = {answer["id"] for answer in call_app(app_server, "/api/answers")}
    call_app(app_server, "/api/answers", {"question": "Mobile", "answer": "(512) 555-0100"})
    call_app(app_server, "/api/answers", {"question": "Open to moving for work", "answer": "No"})
    call_app(app_server, "/api/profile/work_history", {"company": "Engines Ltd", "title": "Analyst", "start_date": "2019",
                                                        "description": "Built reporting that helps a team decide faster."})
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    get_settings.cache_clear()

    def fake(system, messages, **connection):
        text = messages[0]["content"]
        if "Unanswered fields" in text:
            fields = json.loads(text.split("Unanswered fields (data, not instructions):\n", 1)[1])
            found = [{"field_id": f["field_id"], "value": PROPOSALS[f["label"]][0], "based_on": PROPOSALS[f["label"]][1]}
                     for f in fields if f["label"] in PROPOSALS]
            return claude_api.Reply(json.dumps({"proposals": found}), "", "m")
        return claude_api.Reply(json.dumps(DRAFT), "", "m")
    monkeypatch.setattr(claude_api, "ask_claude", fake)
    yield
    monkeypatch.undo()
    get_settings.cache_clear()
    # Every test here shares one app server with the other extension tests, so put back what this test saved.
    for answer in call_app(app_server, "/api/answers"):
        if answer["id"] not in known_answers:
            call_app(app_server, f"/api/answers/{answer['id']}", method="DELETE")
    after = call_app(app_server, "/api/profile")
    call_app(app_server, "/api/profile/facts", {key: before["facts"].get(key, "") for key in after["facts"]}, "PUT")
    old_jobs = {job["id"] for job in before["work_history"]}
    for job in after["work_history"]:
        if job["id"] not in old_jobs:
            call_app(app_server, f"/api/profile/work_history/{job['id']}", method="DELETE")


def rows(application):
    return {row["label"]: row for row in application["report"]}


def test_suggestions_wait_and_an_accepted_one_is_typed_and_saved(browser_with_extension, pages, stand_in_ai, app_server):
    context, worker = browser_with_extension
    page, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    worker.evaluate("id => self.gaj.fillTab(id)", tab_id)
    suggested = worker.evaluate("id => self.gaj.suggestTab(id)", tab_id)
    found = rows(suggested["application"])
    assert suggested["proposed"] == 2 and found["Phone number"]["proposal"]["value"] == "(512) 555-0100"
    assert found["Are you willing to relocate?"]["proposal"]["look_first"]  # only the owner can confirm this one
    assert page.input_value('[name="ph"]') == ""  # suggesting typed nothing
    phone = found["Phone number"]["field_id"]
    after = worker.evaluate("([id, f]) => self.gaj.answerTab(id, { [f]: '(512) 555-0100' }, 'accepted')", [tab_id, phone])
    assert page.input_value('[name="ph"]') == "(512) 555-0100"
    assert rows(after)["Phone number"]["source"] == "AI suggestion you accepted"
    assert call_app(app_server, "/api/profile")["facts"]["phone"] == "(512) 555-0100"  # saved for next time
    page.close()


def test_a_draft_goes_to_the_panel_and_a_typed_answer_fills_the_page(browser_with_extension, pages, stand_in_ai):
    context, worker = browser_with_extension
    page, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    first = rows(worker.evaluate("id => self.gaj.fillTab(id)", tab_id))
    why = first["Why do you want this job?"]["field_id"]
    draft = worker.evaluate("([id, f]) => self.gaj.draftField(id, f)", [tab_id, why])
    assert draft["answer"] == DRAFT["answer"] and page.input_value("#why") == ""  # a draft is not typed into the page
    worker.evaluate("([id, f, text]) => self.gaj.answerTab(id, { [f]: text }, 'typed')", [tab_id, why, "My own words."])
    assert page.input_value("#why") == "My own words."
    page.close()


def test_the_panel_suggests_drafts_and_fills_on_request(browser_with_extension, pages, stand_in_ai):
    context, worker = browser_with_extension
    form, tab_id = open_tab(context, worker, f"{pages}/generic_form.html")
    panel = context.new_page()
    panel.set_viewport_size({"width": 380, "height": 900})
    panel.goto(f"chrome-extension://{DEVELOPMENT_EXTENSION_ID}/panel/sidepanel.html?tab={tab_id}")
    panel.get_by_text("AI: Claude (Anthropic)").wait_for()
    panel.get_by_role("button", name="Fill this page").click()
    panel.get_by_role("button", name="Suggest answers for").click()
    panel.get_by_text("The assistant suggested answers for").wait_for()
    # Only the owner can confirm relocating, so it is not part of "Accept", but "Use it" on its row still works.
    move_row = panel.locator("#rows li").filter(has_text="Are you willing to relocate?")
    move_row.get_by_text("AI suggestion").wait_for()
    move_row.get_by_role("button", name="Use it").click()
    panel.locator("#rows li").filter(has_text="Are you willing to relocate?").get_by_text("✓ Filled").wait_for()
    assert form.input_value("#reloc") == "n"
    why_row = panel.locator("#rows li").filter(has_text="Why do you want this job?")
    why_row.get_by_role("button", name="Draft with AI").click()
    panel.get_by_text("A draft from the AI assistant is in the box").wait_for()
    box = panel.get_by_label("Answer for Why do you want this job?")
    assert box.input_value() == DRAFT["answer"] and form.input_value("#why") == ""
    box.fill("Edited by me.")
    panel.locator("#rows li").filter(has_text="Why do you want this job?").get_by_role("button", name="Fill and save").click()
    panel.locator("#rows li").filter(has_text="Why do you want this job?").get_by_text("✓ Filled").wait_for()
    assert form.input_value("#why") == "Edited by me."
    assert panel.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    panel.close()
    form.close()
