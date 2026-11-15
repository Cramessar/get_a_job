"""Decides whose evidence the letter is written from: the profile inside the skill, or this app's own."""
from dataclasses import dataclass


@dataclass
class Candidate:
    context: dict | None  # the skill's own career profile, when it belongs to this app's owner
    override: dict | None  # otherwise: name and background taken from this app's Profile and résumé
    style_example: dict | None
    source_ids: set[str]


def resolve_candidate(skill: dict, values: dict, resume: str) -> Candidate:
    """The skill's profile is used only when it is the same person as this app's Profile (or the
    Profile has no name yet). A different person never gets the skill owner's history or examples."""
    profile = _default_profile(skill)
    app_name = values.get("full_name", "")
    if profile and (not app_name or _same_person(app_name, profile.get("identity", {}).get("name", ""))):
        example = (skill.get("examples") or {}).get("approved_style_reference")
        return Candidate(profile, None, example, _ids(profile))
    if not app_name or not resume:
        raise ValueError("To write a letter the app needs your name in Profile and a résumé it can read "
                         "(a .docx, .pdf or .txt file marked “In use” in Documents).")
    override = {"name": app_name, "background_text": resume, "location": values.get("location"),
                "phone": values.get("phone"), "email": values.get("email")}
    return Candidate(None, override, None, {"request.candidate_override.background_text"})


def skill_identity(skill: dict) -> dict:
    profile = _default_profile(skill)
    return dict(profile.get("identity", {})) if profile else {}


def _default_profile(skill: dict) -> dict | None:
    profiles = skill.get("candidate_profiles") or []
    wanted = (skill.get("defaults") or {}).get("candidate_profile_id")
    return next((p for p in profiles if p.get("id") == wanted), profiles[0] if profiles else None)


def _same_person(one: str, other: str) -> bool:
    first, second = one.lower().split(), other.lower().split()
    return bool(first and second) and first[-1] == second[-1] and first[0][:3] == second[0][:3]


def _ids(node) -> set[str]:
    """Every "id" in the profile: the evidence the letter is allowed to cite."""
    found = set()
    if isinstance(node, dict):
        if isinstance(node.get("id"), str):
            found.add(node["id"])
        for value in node.values():
            found |= _ids(value)
    elif isinstance(node, list):
        for value in node:
            found |= _ids(value)
    return found
