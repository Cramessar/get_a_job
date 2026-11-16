"""Asks the AI assistant for answers to the fields a fill left blank, and applies the ones the owner accepts."""
import asyncio

from jobs import assistant_jobs, fill_page_jobs
from jobs.answer_draft_jobs import _evidence
from jobs.fill_session_jobs import get_session
from letters.letter_checks import parse_reply
from matching import fill_proposals
from models.assistant_models import AssistantUnavailable
from models.field_models import Proposal

ACCEPTED = "AI suggestion you accepted"
MOST_FIELDS = 80


async def propose(application_id: int) -> dict:
    """Attaches a checked proposal to each blank field the assistant could answer. Nothing is filled."""
    session = get_session(application_id)
    open_fields = {field_id: (field, session.decisions[field_id]) for field_id, (_, field, _) in session.located.items()
                   if field_id in session.decisions and fill_proposals.askable(field, session.decisions[field_id])}
    found, asked = await asyncio.to_thread(proposals_for, application_id, open_fields)
    for field_id, decision in session.decisions.items():  # an older proposal never outlives a new request
        proposal = Proposal(**found[field_id]) if field_id in found else None
        session.decisions[field_id] = decision.model_copy(update={"proposal": proposal})
    return {**await fill_page_jobs._record(session, {}), "proposed": len(found), "asked": asked}


def proposals_for(application_id: int, open_fields: dict) -> tuple[dict, int]:
    """Checked proposals for the given blank fields (field_id -> (field, decision)), wherever they were read,
    and how many fields were asked about. Raises ValueError with a plain reason."""
    if not open_fields:
        raise ValueError("No blank fields are left for the assistant. Press “Fill this page” first if you moved to a new page.")
    evidence = _evidence(application_id)
    if not evidence["resume_text"] and not evidence["work_history"] and not evidence["profile"]:
        raise ValueError("There is nothing to work from yet. Fill in Profile or add a résumé first.")
    fields = [field for field, _ in open_fields.values()][:MOST_FIELDS]
    try:
        reply = assistant_jobs.ask(fill_proposals.SYSTEM, fill_proposals.proposal_messages(fields, evidence))
    except AssistantUnavailable as error:
        raise ValueError(str(error)) from error
    parsed, _ = parse_reply(reply.text)
    if parsed is None:
        raise ValueError("The assistant's answer could not be read. Try again, or use a larger model.")
    return fill_proposals.checked_proposals(parsed, open_fields, evidence), len(fields)


async def accept(application_id: int, field_ids: list[str] | None) -> dict:
    """Types accepted proposals into the page. With no list, accepts every proposal not marked "look first"."""
    session = get_session(application_id)
    chosen = field_ids if field_ids is not None else [
        field_id for field_id, decision in session.decisions.items() if decision.proposal and not decision.proposal.look_first]
    result, filled = None, 0
    for field_id in chosen:
        decision = session.decisions.get(field_id)
        if decision is None or decision.proposal is None or decision.status not in ("blank", "check"):
            continue
        result = await fill_page_jobs.answer_field(application_id, field_id, decision.proposal.value, True, source=ACCEPTED)
        filled += session.decisions[field_id].status == "filled"
    if result is None:
        raise ValueError("There was nothing to accept.")
    return {**result, "accepted": filled}
