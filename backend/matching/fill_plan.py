"""Decides what to do with one form field: fill it, keep it, leave it blank, or flag it.
Pure: it reads the field and the saved data, and touches no page."""
from dataclasses import dataclass, field as dataclass_field

from matching.answer_match import exact_answer, similar_answer
from matching.label_match import key_for_autocomplete, key_for_label
from matching.profile_catalog import catalog_label
from matching.learning_rules import RULES
from models.field_models import FieldOption, PageField, Suggestion
from normalization.label_normalize import clean_label, label_words
from normalization.option_normalize import match_option, same_meaning

DOCUMENT_NAMES = {"resume": "résumé", "cover_letter": "cover letter"}


@dataclass
class Plan:
    action: str  # fill, keep, blank, check
    value: str = ""
    source: str = ""
    note: str = ""
    profile_key: str = ""  # the profile fact this field asks for, when the app could tell
    file_path: str = ""
    chosen: list[FieldOption] = dataclass_field(default_factory=list)
    suggestion: Suggestion | None = None


def plan_field(field: PageField, values: dict, answers: list[dict], documents: dict,
               site_key: str | None = None, typed_answer: str | None = None) -> Plan:
    if field.current_value and typed_answer is None:
        return Plan("keep", field.current_value, note="Already had a value, so the app left it alone.")
    if field.kind == "file":
        return _plan_file(field, documents, site_key)
    found = _find_value(field, values, answers, site_key, typed_answer)
    if found.action != "fill":
        return found
    return _fit_to_choices(field, found)


def file_kind(field: PageField, site_key: str | None) -> str | None:
    if site_key and site_key.startswith("document:"):
        return site_key.split(":", 1)[1]
    words = set(label_words(f"{field.label} {field.html_id} {field.html_name}"))
    if "cover" in words:
        return "cover_letter"
    if words & {"resume", "résumé", "cv", "curriculum"}:
        return "resume"
    return None


def _plan_file(field: PageField, documents: dict, site_key: str | None) -> Plan:
    kind = file_kind(field, site_key)
    if kind is None:
        return Plan("blank", note="The app could not tell which file this upload wants.")
    document = documents.get(kind)
    if document is None:
        return Plan("blank", note=f"No {DOCUMENT_NAMES[kind]} saved. Add one in Documents.")
    return Plan("fill", document["filename"], f"Documents: {DOCUMENT_NAMES[kind]}", file_path=document["path"])


def _find_value(field, values, answers, site_key, typed_answer) -> Plan:
    if typed_answer is not None:
        return Plan("fill", typed_answer, "Typed in the app")
    answers = [a for a in answers if a.get("context_key", "") == field.context_key]
    saved = exact_answer(field.label, answers)
    if saved:
        return Plan("fill", saved["answer"], "Saved answer")
    if field.context_key:
        return Plan("blank", note="This repeated field needs its own answer; a general profile value may describe a different entry.")
    key = site_key or key_for_autocomplete(field.autocomplete) or key_for_label(field.label)
    if key:
        if values.get(key):
            return Plan("fill", values[key], f"Profile: {catalog_label(key)}", profile_key=key)
        return Plan("blank", note=f"Nothing saved for “{catalog_label(key)}” in Profile.", profile_key=key)
    similar = similar_answer(field.label, answers)
    if similar:
        return Plan("check", note="A similar question has a saved answer. Use it only if it fits.",
                    suggestion=Suggestion(question=similar["question"], answer=similar["answer"]))
    return Plan("blank", note="No saved answer for this question.")


def _fit_to_choices(field: PageField, plan: Plan) -> Plan:
    if field.kind in ("select", "radio"):
        position = match_option(plan.value, [option.label for option in field.options])
        if position is None:
            return _no_choice(plan, plan.value)
        plan.chosen = [field.options[position]]
        plan.value = field.options[position].label
    elif field.kind == "checkbox_group":
        if plan.value == RULES["empty_group_answer"]:
            return Plan("blank", plan.value, plan.source, "You saved no selections for this question.")
        for wanted in [part for part in plan.value.split(";") if part.strip()]:
            position = match_option(wanted, [option.label for option in field.options])
            if position is None:
                return _no_choice(plan, wanted.strip())
            plan.chosen.append(field.options[position])
        plan.value = "; ".join(option.label for option in plan.chosen)
    elif field.kind == "checkbox":
        if clean_label(plan.value) not in same_meaning("yes"):
            return Plan("blank", source=plan.source, note="Saved answer is not “Yes”, so the box stays unticked.")
        plan.value = "Ticked"
    return plan


def _no_choice(plan: Plan, wanted: str) -> Plan:
    return Plan("check", plan.value, plan.source, f"None of the choices clearly matched “{wanted}”.", plan.profile_key)
