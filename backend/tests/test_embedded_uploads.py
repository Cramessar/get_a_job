"""Real Chromium regression tests: hidden/dynamic controls, frames, popups, and repeat fills."""
import asyncio

import pytest

from api.browser_api import browser
from config.settings import get_settings
from database import documents_database
from jobs import fill_page_jobs, fill_session_jobs, upload_jobs
from tests.test_fill_pages import PAGES, filled_vault  # reuse its isolated browser and fictional files


@pytest.fixture
async def upload_session(filled_vault, monkeypatch):
    monkeypatch.setenv("GAJ_BROWSER_VIEW_PORT", "6080")
    get_settings.cache_clear()
    application = await fill_session_jobs.open_application("https://example.com/apply")
    session = fill_session_jobs.get_session(application["id"])
    await session.page.set_content((PAGES / "upload_form.html").read_text())
    return session


async def requested(session):
    for _ in range(40):
        result = await upload_jobs.pending_upload(session.application_id)
        if result:
            return result
        await asyncio.sleep(0.025)
    raise AssertionError("The outer app never received the browser's upload request")


async def test_saved_resume_reaches_dynamic_upload_without_typing_or_submitting(upload_session):
    session = upload_session
    await session.page.click("#resume-button")
    request = await requested(session)
    assert request["label"] == "Résumé" and request["accept"] == ".pdf,.docx"
    assert await session.page.locator("#selected").inner_text() == "No file selected"
    saved = documents_database.list_documents()[0]
    result = await upload_jobs.attach_saved(session.application_id, request["request_id"], saved["id"])
    assert result["filename"] == "ada.pdf"
    assert await session.page.locator("#selected").inner_text() == "ada.pdf"
    assert await session.page.input_value('[name="first_name"]') == ""
    assert await session.page.evaluate("window.submitted") is False
    assert await upload_jobs.pending_upload(session.application_id) is None


async def test_computer_upload_is_transient_and_repeat_fill_keeps_it(upload_session):
    session = upload_session
    await session.page.click("#resume-button")
    request = await requested(session)
    before = documents_database.list_documents()
    await upload_jobs.attach_computer(session.application_id, request["request_id"], "chosen.pdf", b"%PDF-1.4 sample")
    assert documents_database.list_documents() == before
    result = await fill_page_jobs.fill_page(session.application_id)
    row = next(row for row in result["report"] if row["kind"] == "file" and row["label"] == "Résumé")
    assert row["status"] == "kept" and row["value"] == "chosen.pdf"
    assert await session.page.locator("#selected").inner_text() == "chosen.pdf"
    assert await session.page.evaluate("window.submitted") is False


async def test_navigation_invalidates_pending_upload(upload_session):
    session = upload_session
    await session.page.click("#resume-button")
    request = await requested(session)
    await session.page.goto("https://example.com/apply")
    assert await upload_jobs.pending_upload(session.application_id) is None
    with pytest.raises(ValueError, match="no longer"):
        await upload_jobs.attach_computer(session.application_id, request["request_id"], "stale.pdf", b"sample")


async def test_iframe_file_chooser_uses_its_actual_input(upload_session):
    session = upload_session
    frame = session.page.frames[1]
    await frame.click("#child-upload")
    request = await requested(session)
    await upload_jobs.attach_computer(session.application_id, request["request_id"], "child.pdf", b"sample")
    assert await frame.eval_on_selector("#child-upload", "el => el.files[0].name") == "child.pdf"
    assert await session.page.evaluate("window.submitted") is False


async def test_popup_file_chooser_is_watched(upload_session):
    session = upload_session
    async with session.page.expect_popup() as opened:
        await session.page.evaluate("window.open('https://example.com/apply')")
    popup = await opened.value
    await popup.wait_for_load_state("domcontentloaded")
    await popup.set_content((PAGES / "upload_form.html").read_text())
    assert session.page == popup
    await popup.click("#resume-button")
    request = await requested(session)
    await upload_jobs.attach_computer(session.application_id, request["request_id"], "popup.pdf", b"sample")
    assert await popup.locator("#selected").inner_text() == "popup.pdf"


async def test_cancelling_does_not_attach_a_file(upload_session):
    session = upload_session
    await session.page.click("#resume-button")
    request = await requested(session)
    await upload_jobs.cancel_upload(session.application_id, request["request_id"])
    assert await upload_jobs.pending_upload(session.application_id) is None
    assert await session.page.locator("#selected").inner_text() == "No file selected"
