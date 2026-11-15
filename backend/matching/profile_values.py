"""Turns the saved profile into one flat list of facts, working out the derived ones."""


def profile_values(facts: dict[str, str], work_history: list[dict], education: list[dict]) -> dict[str, str]:
    """Only facts that have a value appear. A fact that cannot be worked out is left out,
    never filled with a guess: no current job means no current company."""
    values = {key: value for key, value in facts.items() if value}
    name = " ".join(part for part in (values.get("first_name"), values.get("last_name")) if part)
    place = ", ".join(part for part in (values.get("city"), values.get("state")) if part)
    current_job = next((job for job in work_history if job.get("is_current")), None)
    latest_school = education[0] if education else None  # the list arrives newest first
    derived = {
        "full_name": name,
        "location": place,
        "current_company": current_job["company"] if current_job else "",
        "current_title": current_job["title"] if current_job else "",
        "school": latest_school["school"] if latest_school else "",
        "degree": latest_school["degree"] if latest_school else "",
        "field_of_study": latest_school["field_of_study"] if latest_school else "",
        "graduation_year": latest_school["end_date"][:4] if latest_school else "",
    }
    values.update({key: value for key, value in derived.items() if value})
    return values
