"""Keeps the cover letter writing skill: one JSON file in the data folder, replaced on upload.
The file can hold its owner's career profile, so it lives with the saved data and is never committed."""
import json

from config.settings import get_settings

FILE_NAME = "cover_letter_writer.json"
FORMAT = "cover_letter_workflow_config"
NEEDED = ("system_prompt", "schemas")


def check_skill(skill) -> None:
    """Raises ValueError with a plain reason when the file is not a usable writing skill."""
    if not isinstance(skill, dict) or skill.get("format") != FORMAT:
        raise ValueError(f"This is not a cover letter writing skill: its \"format\" should be \"{FORMAT}\".")
    missing = [part for part in NEEDED if not skill.get(part)]
    if missing or "response" not in skill["schemas"]:
        raise ValueError(f"The skill file is missing: {', '.join(missing) or 'schemas.response'}.")


def save_skill(content: bytes) -> dict:
    try:
        skill = json.loads(content.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("The file could not be read as JSON.") from error
    check_skill(skill)
    folder = get_settings().skills_dir
    folder.mkdir(parents=True, exist_ok=True)
    (folder / FILE_NAME).write_text(json.dumps(skill, indent=1), encoding="utf8")
    return skill


def read_skill() -> dict | None:
    path = get_settings().skills_dir / FILE_NAME
    return json.loads(path.read_text(encoding="utf8")) if path.exists() else None


def delete_skill() -> None:
    (get_settings().skills_dir / FILE_NAME).unlink(missing_ok=True)
