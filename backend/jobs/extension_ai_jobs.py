"""The AI assistant and the owner's own answers, for pages filled through the browser extension.
Suggestions and drafts are checked exactly as on the app's Apply tab; nothing is typed until the owner says so."""
from database import applications_database
from filling.site_adapters.detect_site import adapter_for
from jobs.answer_draft_jobs import draft_for
from jobs.extension_jobs import _instruction
from jobs.fill_page_jobs import _saved_data
from jobs.fill_proposal_jobs import proposals_for
from matching import fill_proposals
from matching.fill_plan import plan_field
from models.extension_models import AnswerRequest, DraftRequest, ScanRequest
from models.field_models import FillDecision


def _application(application_id: int) -> dict:
    application = applications_database.get_application(application_id)
    if application is None:
        raise KeyError("That application is no longer in the tracker. Press “Fill this page” again.")
    return application


def suggest(request: ScanRequest) -> dict:
    """Asks the assistant about the fields the last fill left blank, and attaches each checked suggestion to its row."""
    application = _application(request.application_id)
    rows = {row["field_id"]: row for row in application["report"]}
    open_fields = {field.field_id: (field, FillDecision(**rows[field.field_id])) for field in request.fields
                   if field.field_id in rows and fill_proposals.askable(field, FillDecision(**rows[field.field_id]))}
    found, asked = proposals_for(application["id"], open_fields)
    report = [{**row, "proposal": found.get(row["field_id"])} for row in application["report"]]  # older ones are replaced
    applications_database.save_report(application["id"], report)
    return {"application": applications_database.get_application(application["id"]), "proposed": len(found), "asked": asked}


def draft(request: DraftRequest) -> dict:
    application = _application(request.application_id)
    row = next((r for r in application["report"] if r["field_id"] == request.field.field_id), {})
    return draft_for(application["id"], request.field, row.get("profile_key", ""))


def answer(request: AnswerRequest) -> dict:
    """Turns the owner's answers into steps for the page, by the same rules as typing them in the app.
    Nothing is saved here: the extension reports which ones the page accepted, and only those are saved."""
    application = _application(request.application_id)
    values, answers, documents = _saved_data(application["id"])
    steps, refused = [], {}
    for field in request.fields:
        if field.field_id not in request.answers:
            continue
        adapter = adapter_for(field.frame_url or request.url)
        plan = plan_field(field, values, answers, documents, adapter.site_key(field) if adapter else None,
                          typed_answer=request.answers[field.field_id])
        if plan.action == "fill":
            steps.append(_instruction(field, plan, documents, adapter))
        else:
            refused[field.field_id] = plan.note or "That answer does not match this field."
    return {"steps": steps, "refused": refused}
