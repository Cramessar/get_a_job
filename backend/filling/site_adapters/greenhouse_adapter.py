"""Greenhouse application forms (job-boards.greenhouse.io, boards.greenhouse.io, embedded)."""
import re

NAME = "Greenhouse"
URL = re.compile(r"https?://[^/]*greenhouse\.io/", re.IGNORECASE)

# Greenhouse gives its standard fields fixed ids. The upload inputs are both labelled "Attach".
KEYS_BY_ID = {
    "first_name": "first_name", "last_name": "last_name", "preferred_name": "preferred_name",
    "email": "email", "phone": "phone", "country": "country",
    "resume": "document:resume", "cover_letter": "document:cover_letter",
    "gender": "gender", "hispanic_ethnicity": "hispanic_latino", "race": "race_ethnicity",
    "veteran_status": "veteran_status", "disability_status": "disability_status",
}
TITLE = re.compile(r"^Job Application for (?P<role>.+?) at (?P<company>.+)$")


def site_key(field) -> str | None:
    return KEYS_BY_ID.get(field.html_id)


async def fill_special(frame, field, plan):
    return None  # Greenhouse dropdowns are standard type-to-search boxes; the generic filler handles them


def company_and_role(title: str) -> tuple[str, str]:
    found = TITLE.match(title.strip())
    return (found["company"], found["role"]) if found else ("", "")
