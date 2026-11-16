"""Asks the AI assistant for a draft answer to one field on the open application page."""
from database import answers_database, applications_database, documents_database, profile_database
from ingestion.resume_text_ingest import resume_text
from jobs import assistant_jobs
from jobs.fill_session_jobs import get_session
from letters.letter_checks import parse_reply
from matching import answer_draft
from matching.profile_values import profile_values
from models.assistant_models import AssistantUnavailable


def _evidence(application_id: int) -> dict:
    jobs, schools = profile_database.list_entries("work_history"), profile_database.list_entries("education")
    resume = documents_database.default_documents().get("resume")
    application = applications_database.get_application(application_id) or {}
    reusable = [{"question": a["question"], "answer": a["answer"]} for a in answers_database.for_application(application_id)][:40]
    return {"profile": profile_values(profile_database.all_facts(), jobs, schools),
            "work_history": [{k: v for k, v in job.items() if k != "id"} for job in jobs],
            "education": [{k: v for k, v in school.items() if k != "id"} for school in schools],
            "resume_text": resume_text(resume["path"]) if resume else "",
            "job_posting": (application.get("posting_text") or "")[:20000],
            "company": application.get("company", ""), "role": application.get("role", ""),
            "answers_you_already_saved": reusable}


def draft_answer(application_id: int, field_id: str) -> dict:
    """Returns a draft to show. Raises ValueError with a plain reason when no draft can be made."""
    session = get_session(application_id)
    if field_id not in session.located:
        raise KeyError("That field is no longer on the page. Press “Fill this page” again.")
    _, field, _ = session.located[field_id]
    decision = session.decisions.get(field_id)
    return draft_for(application_id, field, decision.profile_key if decision else "")


def draft_for(application_id: int, field, profile_key: str) -> dict:
    """A checked draft for one field, wherever the field was read: the app's own browser or the extension."""
    refusal = answer_draft.why_not(field.label, field.kind, profile_key)
    if refusal:
        raise ValueError(refusal)
    evidence = _evidence(application_id)
    if not evidence["resume_text"] and not evidence["work_history"]:
        raise ValueError("There is nothing to draft from yet. Add a résumé or your work history first.")
    try:
        reply = assistant_jobs.ask(answer_draft.SYSTEM, answer_draft.draft_messages(field.label, evidence))
    except AssistantUnavailable as error:
        raise ValueError(str(error)) from error
    parsed, problems = parse_reply(reply.text)
    if parsed is None:
        raise ValueError("The assistant's answer could not be read. Try again, or use a larger model.")
    return answer_draft.checked_draft(parsed, evidence)
