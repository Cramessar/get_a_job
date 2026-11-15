"""Endpoints for the cover letter writing skill: upload, summary, removal."""
from fastapi import APIRouter, HTTPException, UploadFile

from database import profile_database, skills_database
from jobs import assistant_jobs
from letters.letter_candidate import skill_identity

router = APIRouter(prefix="/api/skill")
LARGEST_FILE = 2 * 1024 * 1024
# Where each contact detail in a skill's profile goes in this app's Profile.
PROFILE_KEYS = {"email": "email", "phone": "phone", "linkedin_url": "linkedin", "github_url": "github"}


def _summary() -> dict:
    skill = skills_database.read_skill()
    assistant = assistant_jobs.in_use()
    summary = {"loaded": skill is not None, "key_set": assistant is not None,  # "key_set": an assistant is ready
               "model": f"{assistant['entry']['label']}{' · ' + assistant['model'] if assistant['model'] else ''}" if assistant else "",
               "stays_local": bool(assistant) and assistant["kind"] == "ollama"}
    if skill:
        identity = skill_identity(skill)
        summary.update(name=skill.get("name", "Unnamed skill"), description=skill.get("description", ""),
                       candidate_name=identity.get("name", ""), has_contact=bool(_contact_facts(identity)))
    return summary


def _contact_facts(identity: dict) -> dict[str, str]:
    facts = {target: identity[source] for source, target in PROFILE_KEYS.items() if identity.get(source)}
    names = (identity.get("name") or "").split()
    if len(names) >= 2:
        facts.update(first_name=names[0], last_name=" ".join(names[1:]))
    if identity.get("preferred_name"):
        facts["preferred_name"] = identity["preferred_name"]
    place = [part.strip() for part in (identity.get("location") or "").split(",")]
    if len(place) == 2 and all(place):
        facts.update(city=place[0], state=place[1])
    return facts


@router.get("")
def read_skill():
    return _summary()


@router.post("")
async def upload_skill(file: UploadFile):
    content = await file.read()
    if not content or len(content) > LARGEST_FILE:
        raise HTTPException(400, "The file is empty or larger than 2 MB.")
    try:
        skills_database.save_skill(content)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    return _summary()


@router.post("/copy-contact")
def copy_contact_to_profile():
    """Fills Profile boxes that are still empty from the skill's contact details. Never overwrites."""
    skill = skills_database.read_skill()
    have = profile_database.all_facts()
    new = {key: value for key, value in _contact_facts(skill_identity(skill or {})).items() if not have.get(key)}
    profile_database.save_facts(new)
    return {"copied": sorted(new)}


@router.delete("")
def remove_skill():
    skills_database.delete_skill()
    return _summary()
