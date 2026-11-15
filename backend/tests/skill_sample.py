"""A small made-up writing skill and model reply for the tests. Nobody here is a real person."""
import copy
import json

LETTER = {
    "type": "object", "additionalProperties": False,
    "required": ["candidate", "application", "date", "salutation", "paragraphs", "closing", "signature"],
    "properties": {
        "candidate": {"type": "object", "required": ["name", "location", "phone", "email"], "properties": {
            "name": {"type": "string", "minLength": 1}, "location": {"type": ["string", "null"]},
            "phone": {"type": ["string", "null"]}, "email": {"type": ["string", "null"]}}},
        "application": {"type": "object", "properties": {"company": {"type": ["string", "null"]}, "role": {"type": ["string", "null"]}}},
        "date": {"type": "string"}, "salutation": {"type": "string"},
        "paragraphs": {"type": "array", "minItems": 1, "items": {"type": "string", "minLength": 1}},
        "closing": {"type": "string"}, "signature": {"type": "string"}},
}
SKILL = {
    "format": "cover_letter_workflow_config", "name": "Sample writer", "description": "Writes sample letters.",
    "defaults": {"candidate_profile_id": "ada", "timezone": "America/Chicago"},
    "system_prompt": "Write a cover letter as JSON.",
    "evidence_rules": [{"id": "no_fabrication", "rule": "Invent nothing."}],
    "candidate_profiles": [{
        "id": "ada",
        "identity": {"name": "Ada Lovelace", "preferred_name": "Addie", "location": "Austin, TX", "phone": "512-555-0100",
                     "email": "ada@example.com", "linkedin_url": "https://linkedin.com/in/example"},
        "experience": [{"id": "engines_ltd", "employer": "Engines Ltd",
                        "facts": [{"id": "engines_01", "statement": "Led four analysts."}]}],
    }],
    "schemas": {
        "request": {"type": "object", "required": ["context", "job"]},
        "response": {"type": "object", "additionalProperties": False,
                     "required": ["status", "letter", "fit_notes", "clarification_questions", "evidence_notes"],
                     "properties": {"status": {"enum": ["draft", "needs_input"]}, "letter": {"anyOf": [LETTER, {"type": "null"}]},
                                    "fit_notes": {"type": "array"}, "clarification_questions": {"type": "array"},
                                    "evidence_notes": {"type": "array", "items": {"type": "object", "required": ["claim", "source_ids"],
                                                                                    "properties": {"source_ids": {"type": "array", "items": {"type": "string"}}}}}}},
    },
    "document_format": {"body": {"font_family": "Calibri", "font_size_pt": 11}},
    "examples": {"approved_style_reference": {"label": "Ada's approved letter", "response": {"note": "ADA-ONLY-EXAMPLE"}}},
}


def skill_bytes(**changes) -> bytes:
    return json.dumps({**copy.deepcopy(SKILL), **changes}).encode()


def reply(source_id="engines_01", name="Ada Lovelace") -> dict:
    return {
        "status": "draft",
        "letter": {"candidate": {"name": name, "location": "Austin, TX", "phone": None, "email": "ada@example.com"},
                   "application": {"company": "Acme", "role": "Analyst"}, "date": "November 15, 2026",
                   "salutation": "Dear Acme Hiring Team,", "paragraphs": ["I led four analysts.", "I would like to talk."],
                   "closing": "Sincerely,", "signature": name},
        "fit_notes": [{"requirement": "SQL", "evidence_status": "not_established", "note": "Sources do not establish SQL."}],
        "clarification_questions": [],
        "evidence_notes": [{"claim": "Led four analysts.", "source_ids": [source_id], "classification": "direct_evidence"}],
    }
