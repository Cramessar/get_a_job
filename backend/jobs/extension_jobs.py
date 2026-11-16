"""Filling a page in the owner's own browser through the extension. The extension reads the page and types;
every decision about what goes in a field is made here, by the same rules as the app's own browser."""
from urllib.parse import urlsplit

from database import applications_database, documents_database
from filling.site_adapters.detect_site import adapter_for
from jobs.fill_page_jobs import STATUS_FOR, _saved_data
from matching.fill_plan import plan_field
from matching.learning_rules import remember_field
from models.extension_models import LearnRequest, OutcomesRequest, PlanRequest
from models.field_models import FillDecision
from normalization.option_normalize import same_meaning


def _application(request: PlanRequest) -> dict:
    """The tab's application while it stays on the same site; otherwise one already saved for this address, or a new one."""
    host = urlsplit(request.url).hostname
    if request.application_id:
        known = applications_database.get_application(request.application_id)
        if known and urlsplit(known["url"]).hostname == host:
            return known
    same = next((a for a in applications_database.list_applications() if a["url"] == request.url), None)
    return same or applications_database.create_application(request.url)


def _instruction(field, plan, documents: dict, adapter) -> dict:
    """What the extension must do on the page to put this plan's value in."""
    step = {"field_id": field.field_id, "frame_id": field.frame_id, "kind": field.kind, "value": plan.value}
    if field.kind in ("radio", "checkbox_group"):
        step["option_ids"] = [option.option_id for option in plan.chosen]
    elif field.kind == "select":
        step["option_index"] = int(plan.chosen[0].option_id)
    elif field.kind == "combobox":
        step["wordings"] = sorted(same_meaning(plan.value))  # the choice to click must read as one of these
    elif field.kind == "file":
        document = next((d for d in documents.values() if d["path"] == plan.file_path), None)
        step["document"] = {"id": document["id"], "filename": document["filename"]} if document else None
    hint = getattr(adapter, "EXTENSION_HINTS", {}).get(field.html_name) if adapter else None
    if hint:
        step["hint"] = hint
    return step


def plan_page(request: PlanRequest) -> dict:
    application = _application(request)
    values, answers, documents = _saved_data(application["id"])
    decisions, steps, page_adapter = [], [], None
    for field in request.fields:
        adapter = adapter_for(field.frame_url or request.url)
        page_adapter = page_adapter or adapter
        plan = plan_field(field, values, answers, documents, adapter.site_key(field) if adapter else None)
        if plan.action == "fill":
            steps.append(_instruction(field, plan, documents, adapter))
        label = field.label or field.html_name or "Field with no readable label"
        decisions.append(FillDecision(field_id=field.field_id, label=label[:300], kind=field.kind, required=field.required,
                                      status=STATUS_FOR.get(plan.action, "filled"), value=plan.value, source=plan.source,
                                      note=plan.note, profile_key=plan.profile_key, suggestion=plan.suggestion).model_dump())
    changes = {}
    if page_adapter and not application["site"]:
        company, role = page_adapter.company_and_role(request.title)
        changes.update(site=page_adapter.NAME, **({"company": company, "role": role} if company and not application["company"] else {}))
    if any(d["kind"] == "file" and d["status"] == "filled" and d["source"].startswith("Documents: résumé") for d in decisions):
        changes["resume_filename"] = documents["resume"]["filename"]
    applications_database.save_report(application["id"], decisions)
    application = applications_database.update_application(application["id"], changes)
    return {"application": application, "steps": steps}


SOURCES = {"typed": "Typed in the app", "accepted": "AI suggestion you accepted"}


def record_outcomes(request: OutcomesRequest) -> dict:
    """A field the page did not accept is flagged for the owner, with the reason. An answer of the owner's own
    that the page did accept is saved for next time, by the usual learning rules."""
    application = applications_database.get_application(request.application_id)
    if application is None:
        raise KeyError("That application is no longer in the tracker.")
    fields = {field.field_id: field for field in request.fields}
    rows = {row["field_id"]: row for row in application["report"]}
    for outcome in request.outcomes:
        row = rows.get(outcome.field_id)
        if row is None:
            continue
        if not outcome.worked:
            rows[outcome.field_id] = {**row, "status": "check", "note": outcome.note or "The page did not accept the value."}
        elif outcome.field_id in request.answered and outcome.field_id in fields:
            value, field = request.answered[outcome.field_id], fields[outcome.field_id]
            remember_field(field.model_copy(update={"current_value": value}), application["id"],
                           field.frame_url or request.url or application["url"], source=SOURCES[request.source],
                           site_key=row.get("profile_key") or None)
            rows[outcome.field_id] = {**row, "status": "filled", "value": value, "source": SOURCES[request.source],
                                      "note": "", "proposal": None, "suggestion": None}
    applications_database.save_report(application["id"], list(rows.values()))
    return applications_database.get_application(application["id"])


def learn(request: LearnRequest) -> dict:
    """Saves what the owner typed into fields the app had left blank or flagged, by the usual learning rules."""
    application = applications_database.get_application(request.application_id)
    if application is None:
        raise KeyError("That application is no longer in the tracker.")
    rows = {row["field_id"]: row for row in application["report"]}
    host, learned = urlsplit(request.url).hostname or "the page", 0
    for field in request.fields:
        row = rows.get(field.field_id)
        if not row or row["status"] not in ("blank", "check") or field.kind == "file" or not field.current_value:
            continue
        result = remember_field(field, application["id"], field.frame_url or request.url,
                                source=f"Learned on {host}", site_key=row.get("profile_key") or None)
        if result:
            value = "Yes" if field.kind == "checkbox" else field.current_value
            rows[field.field_id] = {**row, "status": "kept", "value": value, "note": f"Saved to {result['destination']}.",
                                    "suggestion": None}
            learned += 1
    applications_database.save_report(application["id"], list(rows.values()))
    return {"learned": learned, "application": applications_database.get_application(application["id"])}


def document_path(document_id: int) -> tuple[str, str]:
    document = documents_database.get_document(document_id)
    if document is None:
        raise KeyError("That saved file is no longer available.")
    return document["path"], document["filename"]
