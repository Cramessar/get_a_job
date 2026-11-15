"""Resume dates keep their original precision: a year never becomes an invented month."""
import re

MONTHS = {name: index for index, name in enumerate(
    ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
DATE = rf"(?:{MONTH}\s+(?:19|20)\d{{2}}|(?:0?[1-9]|1[0-2])/(?:19|20)\d{{2}}|(?:19|20)\d{{2}}-(?:0[1-9]|1[0-2])|(?:19|20)\d{{2}})"
SPAN = re.compile(rf"(?<!\w)(?P<start>{DATE})\s*(?:-|–|—|to)\s*(?P<end>{DATE}|present|current|now)\b", re.I)
SINGLE = re.compile(rf"(?<!\w){DATE}(?!\w)", re.I)


def normalize_date(value: str) -> str:
    value = value.strip().lower()
    if value in ("present", "current", "now"):
        return ""
    if re.fullmatch(r"\d{4}(?:-\d{2})?", value):
        return value
    if "/" in value:
        month, year = value.split("/")
        return f"{year}-{int(month):02}"
    month, year = value.split()
    return f"{year}-{MONTHS[month[:3]]:02}"


def dates_in(line: str, single=False) -> dict | None:
    match = SPAN.search(line)
    if match:
        end = normalize_date(match["end"])
        return {"start_date": normalize_date(match["start"]), "end_date": end,
                "is_current": not end, "remaining": line[:match.start()] + line[match.end():]}
    match = SINGLE.search(line) if single else None
    if match:
        return {"start_date": "", "end_date": normalize_date(match[0]), "is_current": False,
                "remaining": line[:match.start()] + line[match.end():]}
    return None
