"""Reads a saved résumé with the AI assistant in use and returns proposals for the review screen."""
from database import documents_database
from ingestion import resume_ai_ingest
from ingestion.resume_text_ingest import resume_text
from jobs import assistant_jobs
from letters.letter_checks import parse_reply
from models.assistant_models import AssistantUnavailable

LONGEST_RESUME = 60000  # characters


def read_with_assistant(document_id: int) -> dict:
    """Raises ValueError with a plain reason when the résumé cannot be read this way."""
    document = documents_database.get_document(document_id)
    if not document or document["kind"] != "resume":
        raise ValueError("That résumé is no longer available.")
    text = resume_text(document["path"])
    if not text.strip():
        raise ValueError("This file has no readable text, so there is nothing to send to the assistant.")
    if len(text) > LONGEST_RESUME:
        raise ValueError("This file is too long to be one résumé.")
    assistant = assistant_jobs.in_use()
    try:
        reply = assistant_jobs.ask(resume_ai_ingest.SYSTEM, resume_ai_ingest.reading_messages(text))
    except AssistantUnavailable as error:
        raise ValueError(str(error)) from error
    parsed, problems = parse_reply(reply.text)
    if parsed is None:
        raise ValueError("The assistant's answer could not be read. Try again, or use a larger model. " + problems[0])
    found = resume_ai_ingest.grounded(parsed, text)
    left_out = found.pop("left_out")
    warnings = [f"Read by {assistant['entry']['label']}. Only details found word for word in your résumé were kept; check them all."]
    if left_out:
        warnings.append(f"{left_out} {'detail' if left_out == 1 else 'details'} from the assistant could not be found in the résumé text and "
                        f"{'was' if left_out == 1 else 'were'} left out.")
    if not found["work_history"]:
        warnings.append("No jobs were identified. Add them by hand in the experience step.")
    return {**found, "warnings": warnings, "source_text": text}
