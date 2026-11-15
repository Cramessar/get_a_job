"""Checks the model's reply before anyone sees it: valid JSON, the skill's schema, known evidence only."""
import json
import re

from jsonschema import Draft202012Validator

FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)


def parse_reply(text: str) -> tuple[dict | None, list[str]]:
    cleaned = FENCE.sub("", text.strip())
    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as error:
        return None, [f"The response is not valid JSON ({error.msg} at character {error.pos})."]
    if not isinstance(result, dict):
        return None, ["The response must be one JSON object."]
    return result, []


def reply_problems(result: dict, response_schema: dict, allowed_ids: set[str]) -> list[str]:
    problems = []
    for error in sorted(Draft202012Validator(response_schema).iter_errors(result), key=lambda e: list(e.path)):
        where = "/".join(str(part) for part in error.path) or "response"
        problems.append(f"{where}: {error.message[:200]}")
    if problems:
        return problems[:8]
    for note in result.get("evidence_notes", []):
        unknown = [source for source in note["source_ids"] if source not in allowed_ids]
        if unknown:
            problems.append(f"evidence_notes cites unknown source ids {unknown}; cite only ids present in the supplied data.")
    return problems[:8]


def request_problems(request: dict, request_schema: dict | None) -> list[str]:
    if not request_schema:
        return []
    return [error.message[:200] for error in Draft202012Validator(request_schema).iter_errors(request)][:5]


def body_words(letter: dict) -> int:
    return sum(len(paragraph.split()) for paragraph in letter.get("paragraphs", []))
