"""Lever application forms (jobs.lever.co/<company>/<id>/apply)."""
import re

from filling.page_fill import QUICK, control

NAME = "Lever"
URL = re.compile(r"https?://jobs\.(eu\.)?lever\.co/", re.IGNORECASE)

# Lever names its standard inputs the same on every posting.
KEYS_BY_NAME = {
    "name": "full_name", "email": "email", "phone": "phone", "org": "current_company",
    "location": "location", "resume": "document:resume", "coverLetter": "document:cover_letter",
    "urls[LinkedIn]": "linkedin", "urls[GitHub]": "github", "urls[Portfolio]": "portfolio",
}


# For the browser extension: Lever's location box counts only once a suggestion from its list is clicked.
EXTENSION_HINTS = {"location": {"pick_suggestion": ".dropdown-results > *"}}


def site_key(field) -> str | None:
    return KEYS_BY_NAME.get(field.html_name)


async def fill_special(frame, field, plan):
    """Lever's location box only counts once a suggestion from its list is clicked."""
    if field.html_name != "location":
        return None
    target = control(frame, field.field_id)
    await target.click(timeout=QUICK)
    await target.fill("")
    await target.press_sequentially(plan.value, delay=15)
    first = frame.locator(".dropdown-results > *:visible").first
    try:
        await first.wait_for(state="visible", timeout=4000)
    except Exception:
        return False, "Lever offered no location suggestions. Pick the location on the page."
    await first.click(timeout=QUICK)
    return True, ""


def company_and_role(title: str) -> tuple[str, str]:
    parts = [part.strip() for part in title.split(" - ", 1)]
    return (parts[0], parts[1]) if len(parts) == 2 and all(parts) else ("", "")
