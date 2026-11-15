"""One fill run: read the page, decide each field, type the values, record what happened.
Coordinates the other folders; the reading, deciding and typing live in them."""
from urllib.parse import urlparse

from database import answers_database, applications_database, documents_database, profile_database
from filling.page_fill import apply_plan
from filling.site_adapters.detect_site import adapter_for
from ingestion.page_fields_ingest import form_frames, scan_frame
from jobs.fill_session_jobs import FillSession, get_session, report
from matching.fill_plan import Plan, plan_field
from matching.profile_catalog import catalog
from matching.profile_values import profile_values
from models.field_models import FillDecision, PageField

STATUS_FOR = {"keep": "kept", "blank": "blank", "check": "check"}


def _saved_data(application_id: int | None = None) -> tuple[dict, list, dict]:
    values = profile_values(profile_database.all_facts(), profile_database.list_entries("work_history"),
                            profile_database.list_entries("education"))
    return values, answers_database.list_answers(), documents_database.default_documents(application_id)


async def _scan(session: FillSession) -> list[PageField]:
    session.located.clear()
    fields = []
    try:  # embedded frames finish loading after the page itself; give them a moment
        await session.page.wait_for_load_state("load", timeout=5000)
    except Exception:
        pass
    for frame in form_frames(session.page):
        adapter = adapter_for(frame.url)
        for page_field in await scan_frame(frame):
            session.located[page_field.field_id] = (frame, page_field, adapter)
            fields.append(page_field)
    return fields


async def _decide(session: FillSession, field_id: str, saved, typed_answer: str | None = None) -> FillDecision:
    frame, page_field, adapter = session.located[field_id]
    values, answers, documents = saved
    site_key = adapter.site_key(page_field) if adapter else None
    plan: Plan = plan_field(page_field, values, answers, documents, site_key, typed_answer)
    status, note = STATUS_FOR.get(plan.action, "filled"), plan.note
    if plan.action == "fill":
        special = await adapter.fill_special(frame, page_field, plan) if adapter else None
        worked, problem = special if special is not None else await apply_plan(frame, page_field, plan)
        if not worked:
            status, note = "check", problem
    label = page_field.label or page_field.html_name or "Field with no readable label"
    return FillDecision(field_id=field_id, label=label[:300], kind=page_field.kind, required=page_field.required,
                        status=status, value=plan.value, source=plan.source, note=note,
                        profile_key=plan.profile_key, suggestion=plan.suggestion)


async def fill_page(application_id: int) -> dict:
    session = get_session(application_id)
    async with session.upload.lock:
        return await _fill_locked(session, application_id)


async def _fill_locked(session, application_id):
    saved = _saved_data(application_id)
    fields = await _scan(session)
    session.decisions = {f.field_id: await _decide(session, f.field_id, saved) for f in fields}
    for late in await _scan(session):  # answering one question can reveal follow-up questions
        if late.field_id not in session.decisions:
            session.decisions[late.field_id] = await _decide(session, late.field_id, saved)
    return await _record(session, saved[2])


async def answer_field(application_id: int, field_id: str, answer: str, save: bool) -> dict:
    """The owner typed an answer in the app for one field: put it on the page, and remember it."""
    session = get_session(application_id)
    if field_id not in session.located:
        raise KeyError("That field is no longer on the page. Press “Fill this page” again.")
    old = session.decisions.get(field_id)
    async with session.upload.lock:
        decision = await _decide(session, field_id, _saved_data(application_id), typed_answer=answer)
    if save and decision.status == "filled":
        _remember(old.profile_key if old else "", decision.label, answer, "Typed in the app")
    session.decisions[field_id] = decision
    return await _record(session, {})


async def learn_from_page(application_id: int) -> dict:
    """Saves what the owner typed on the page into fields the app had left blank or flagged."""
    session = get_session(application_id)
    host = urlparse(session.page.url).hostname or "the page"
    learned = 0
    for page_field in await _scan(session):
        old = session.decisions.get(page_field.field_id)
        value = "Yes" if page_field.kind == "checkbox" and page_field.current_value else page_field.current_value
        if not old or old.status not in ("blank", "check") or not value or page_field.kind == "file" or not page_field.label:
            continue
        _remember(old.profile_key, page_field.label, value, f"Learned on {host}")
        session.decisions[page_field.field_id] = old.model_copy(update={
            "status": "kept", "value": value, "note": "Saved for next time.", "suggestion": None})
        learned += 1
    return {**await _record(session, {}), "learned": learned}


def _remember(profile_key: str, question: str, answer: str, source: str) -> None:
    """A stored profile fact goes to the profile; anything else goes to the answer bank."""
    stored_facts = {entry.key for entry in catalog() if not entry.derived}
    if profile_key in stored_facts:
        profile_database.save_facts({profile_key: answer})
    else:
        answers_database.save_answer(question, answer, source)


async def _record(session: FillSession, documents: dict) -> dict:
    changes = {}
    application = applications_database.get_application(session.application_id) or {}
    adapter = next((a for _, _, a in session.located.values() if a), None)
    if adapter and not application.get("site"):
        changes["site"] = adapter.NAME
        company, role = adapter.company_and_role(await session.page.title())
        if company and not application.get("company"):
            changes.update(company=company, role=role)
    if "resume" in documents and any(d.source.startswith("Documents: résumé") for d in session.decisions.values()):
        changes["resume_filename"] = documents["resume"]["filename"]
    applications_database.save_report(session.application_id, report(session))
    return applications_database.update_application(session.application_id, changes)
