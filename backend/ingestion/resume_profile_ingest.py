"""Extracts editable profile candidates locally. It does not write facts or call an AI API."""
import json
import re
from pathlib import Path

from ingestion.resume_entries_ingest import contains_word, entries_from, tokens

VOCABULARY = json.loads((Path(__file__).parents[1] / "normalization/alias_maps/resume_sections.json").read_text())


def parse_resume(text: str) -> dict:
    sections = {key: [] for key in ("contact", "work", "education", "other")}
    current = "contact"
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        heading = re.sub(r"\s+", " ", line.strip("# :")).lower()
        section = next((key for key in ("work", "education", "other") if heading in VOCABULARY[key]), None)
        if section:
            current = section
        else:
            sections[current].append(line)
    facts = _contact(sections["contact"])
    work = entries_from(sections["work"], "work", VOCABULARY)
    schools = entries_from(sections["education"], "education", VOCABULARY)
    warnings = []
    if not text.strip():
        warnings.append("No readable text was found. Try a text-based PDF, DOCX, or TXT file, or enter your details manually.")
    else:
        if not work:
            warnings.append("Work history could not be separated confidently. Add or check your jobs in the experience step.")
        if not schools:
            warnings.append("No education entries were identified. You can add them manually or leave them empty.")
        if any(not job["title"] or not job["company"] for job in work):
            warnings.append("Some job headers are unclear. Check the company and title against the extracted text.")
        warnings.append("Check every imported detail. Layouts vary; missing information stays blank and year-only dates keep their precision.")
    return {"facts": facts, "work_history": work, "education": schools, "warnings": warnings,
            "source_text": text[:100000]}


def _contact(lines: list[str]) -> dict:
    text = "\n".join(lines)
    facts = {}
    email = re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", text)
    phone = re.search(r"(?<!\d)(?:\+\d{1,3}[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]\d{3}[ .-]\d{4}(?!\d)", text)
    if email:
        facts["email"] = email[0]
    if phone:
        facts["phone"] = phone[0]
    for key, host in (("linkedin", "linkedin.com/in/"), ("github", "github.com/")):
        link = re.search(r"(?:https?://)?(?:www\.)?" + re.escape(host) + r"[^\s|,]+", text, re.I)
        if link:
            facts[key] = link[0].rstrip(".;)")
            if not facts[key].startswith(("https://", "http://")):
                facts[key] = "https://" + facts[key]
    if lines:
        name = tokens(lines[0].strip("# "))[0]
        words = name.split()
        if (2 <= len(words) <= 4 and all(re.fullmatch(r"[^\W\d_][^\d@|,]*", w) for w in words)
                and not contains_word(name, VOCABULARY["titles"])):
            facts.update(first_name=words[0], last_name=" ".join(words[1:]))
    for part in [p for line in lines for p in tokens(line)]:
        place = re.fullmatch(r"([A-Za-z .'-]+),\s*([A-Z]{2})(?:\s+(\d{5}(?:-\d{4})?))?", part)
        if place:
            facts.update(city=place[1], state=place[2])
            if place[3]:
                facts["postal_code"] = place[3]
            break
    return facts
