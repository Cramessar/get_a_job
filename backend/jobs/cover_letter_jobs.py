"""Writing one cover letter from start to finish: gather the inputs, ask the model, check the reply,
save it, and turn it into a Word file. Coordinates the other folders."""
from datetime import datetime
from zoneinfo import ZoneInfo

from database import applications_database, documents_database, letters_database, profile_database, skills_database
from formatting.cover_letter_docx_format import letter_docx, letter_filename
from ingestion.page_fields_ingest import form_frames
from ingestion.resume_text_ingest import resume_text
from jobs import assistant_jobs
from jobs.fill_session_jobs import get_session
from models.assistant_models import AssistantUnavailable
from letters import letter_checks, letter_prompt
from letters.letter_candidate import resolve_candidate
from matching.profile_values import profile_values

ATTEMPTS = 2
LONGEST_POSTING = 60000  # characters; a real posting is a small fraction of this


class LetterProblem(Exception):
    """Raised with a plain-language reason when a letter cannot be written or saved."""


async def read_posting(application_id: int) -> dict:
    """Copies the visible text of the application's open browser tab into its saved posting."""
    session = get_session(application_id)
    parts = []
    for frame in form_frames(session.page):
        try:
            parts.append(await frame.inner_text("body", timeout=5000))
        except Exception:
            continue
    text = "\n\n".join(part.strip() for part in parts if part.strip())
    if not text:
        raise LetterProblem("The browser tab has no readable text. Paste the posting instead.")
    if len(text) > LONGEST_POSTING:
        raise LetterProblem("The page is too long to be one job posting. Paste just the posting instead.")
    return applications_database.update_application(application_id, {"posting_text": text})


def write_letter(application_id: int) -> dict:
    skill = skills_database.read_skill()
    application = applications_database.get_application(application_id)
    if skill is None:
        raise LetterProblem("No writing skill is loaded. Add one at the top of the Cover letters tab.")
    if application is None or not application["posting_text"].strip():
        raise LetterProblem("There is no job posting text for this application yet.")
    values = profile_values(profile_database.all_facts(), profile_database.list_entries("work_history"),
                            profile_database.list_entries("education"))
    resume_file = documents_database.default_documents().get("resume")
    resume = resume_text(resume_file["path"]) if resume_file else ""
    try:
        candidate = resolve_candidate(skill, values, resume)
    except ValueError as error:
        raise LetterProblem(str(error)) from error
    request = letter_prompt.build_request(skill, candidate, _today(skill), application["posting_text"],
                                          application["url"], resume, application["letter_notes"])
    bad_request = letter_checks.request_problems(request, skill["schemas"].get("request"))
    if bad_request:
        raise LetterProblem("The skill does not accept this request: " + "; ".join(bad_request))
    result, model = _ask_until_valid(skill, candidate, request)
    return letters_database.save_letter(application_id, result, model)


def _ask_until_valid(skill, candidate, request) -> tuple[dict, str]:
    messages = [letter_prompt.first_message(candidate, request)]
    allowed = letter_prompt.allowed_source_ids(candidate, request)
    problems: list[str] = []
    for _ in range(ATTEMPTS):
        try:
            reply = assistant_jobs.ask(letter_prompt.system_text(skill), messages)
        except AssistantUnavailable as error:
            raise LetterProblem(str(error)) from error
        result, problems = letter_checks.parse_reply(reply.text)
        if result is not None:
            problems = letter_checks.reply_problems(result, skill["schemas"]["response"], allowed)
        if not problems:
            return result, reply.model
        messages += [{"role": "assistant", "content": reply.content}, letter_prompt.correction_message(problems)]
    raise LetterProblem("The letter failed the skill's checks twice, so it was not saved: " + "; ".join(problems[:3]))


def save_as_word(letter_id: int) -> dict:
    """Builds the Word file and makes it the cover letter attached for this one application."""
    saved = letters_database.get_letter(letter_id)
    if saved is None or saved["result"].get("letter") is None:
        raise LetterProblem("There is no finished letter to save.")
    letter = saved["result"]["letter"]
    skill = skills_database.read_skill() or {}
    content = letter_docx(letter, skill.get("document_format"))
    document = documents_database.save_document("cover_letter", letter_filename(letter), content, saved["application_id"])
    return letters_database.update_letter(letter_id, document_id=document["id"])


def _today(skill: dict) -> str:
    zone = (skill.get("defaults") or {}).get("timezone")
    try:
        now = datetime.now(ZoneInfo(zone)) if zone else datetime.now()
    except Exception:
        now = datetime.now()
    return now.date().isoformat()
