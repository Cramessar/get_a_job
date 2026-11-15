"""Conservative, local extraction of dated work and education blocks for human review."""
import re

from ingestion.resume_dates_ingest import dates_in


def tokens(line: str) -> list[str]:
    return [part.strip(" ,|–—\t") for part in re.split(r"\s*\|\s*|\t+|\s{2,}|\s+[-–—]\s+|\s+at\s+", line)
            if part.strip(" ,|–—\t")]


def contains_word(text: str, words: list[str]) -> bool:
    return any(re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", text, re.I) for word in words)


def is_detail(line: str, vocabulary: dict) -> bool:
    return (bool(re.match(r"^[•●▪*\-]\s*", line)) or len(line.split()) > 18
            or contains_word(line.split(" ", 1)[0], vocabulary["responsibilities"]))


def entries_from(lines: list[str], kind: str, vocabulary: dict) -> list[dict]:
    anchors = [(i, dates_in(line, single=kind == "education") or (kind == "work" and _undated_current(line, vocabulary)))
               for i, line in enumerate(lines) if not is_detail(line, vocabulary)]
    anchors = [(i, date) for i, date in anchors if date]
    starts = []
    for index, (i, date) in enumerate(anchors):
        start = i
        previous = anchors[index - 1][0] if index else -1
        header_parts = tokens(date["remaining"])
        # Headers commonly span company / title / location above the date line.
        for j in range(i - 1, max(previous, i - 4), -1):
            vocabulary_key = "titles" if kind == "work" else "degrees"
            primary = [p for p in header_parts if contains_word(p, vocabulary[vocabulary_key])]
            other = [p for p in header_parts if p not in primary and not re.fullmatch(r"[^,]+,\s*[A-Z]{2}", p)]
            if primary and other:
                break
            if is_detail(lines[j], vocabulary):
                break
            start = j
            header_parts.extend(tokens(lines[j]))
        starts.append(start)
    results = []
    for index, (i, date) in enumerate(anchors):
        stop = starts[index + 1] if index + 1 < len(starts) else len(lines)
        header = [part for line in [*lines[starts[index]:i], date["remaining"]] for part in tokens(line)]
        after = list(lines[i + 1:stop])
        # Some resumes put the date before the title and company.
        while len(header) < 2 and after and not is_detail(after[0], vocabulary):
            header.extend(tokens(after.pop(0)))
        source = "\n".join(lines[starts[index]:stop])
        entry = (_job(header, after, vocabulary) if kind == "work" else _school(header, vocabulary))
        entry.update(start_date=date["start_date"], end_date=date["end_date"], source=source)
        if kind == "work":
            entry["is_current"] = date["is_current"]
        results.append(entry)
    return results[:50]


def _undated_current(line: str, vocabulary: dict) -> dict | None:
    """'Shift Supervisor | Current concurrent role': a job marked current with no dates at all.
    It is still a job; its start date stays blank instead of being invented."""
    parts = tokens(line)
    marker = [part for part in parts if re.search(r"(?<!\w)(?:current|present|ongoing)(?!\w)", part, re.I)
              and not contains_word(part, vocabulary["titles"])]
    rest = [part for part in parts if part not in marker]
    if not marker or not any(contains_word(part, vocabulary["titles"]) for part in rest):
        return None
    return {"start_date": "", "end_date": "", "is_current": True, "remaining": " | ".join(rest)}


def _job(parts: list[str], after: list[str], vocabulary: dict) -> dict:
    title = next((p for p in parts if contains_word(p, vocabulary["titles"])), "")
    others = [p for p in parts if p != title]
    location = next((p for p in others if re.fullmatch(r"[^,]+,\s*[A-Z]{2}(?:\s+\d{5})?", p) or p.lower() == "remote"), "")
    company = next((p for p in others if p != location), "")
    # Unclassified header text stays visible in source, never silently becomes a responsibility.
    return {"company": company, "title": title, "location": location, "description": "\n".join(after).strip()}


def _school(parts: list[str], vocabulary: dict) -> dict:
    degree = next((p for p in parts if contains_word(p, vocabulary["degrees"])), "")
    school = next((p for p in parts if p != degree and not p.lower().startswith("gpa")), "")
    pieces = re.split(r"\s+in\s+|,\s*", degree, maxsplit=1, flags=re.I)
    return {"school": school, "degree": pieces[0], "field_of_study": pieces[1] if len(pieces) > 1 else "", "grade": ""}
