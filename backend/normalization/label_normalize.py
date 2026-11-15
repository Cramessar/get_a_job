"""Cleans a form label or question so two wordings of the same thing compare equal."""
import re

REQUIRED_MARKS = re.compile(r"\((required|optional)\)|[*✱]", re.IGNORECASE)
NOT_WORD = re.compile(r"[^\w]+", re.UNICODE)


def clean_label(text: str) -> str:
    """'First Name *' -> 'first name'. Lowercase, no punctuation, no required marks."""
    text = REQUIRED_MARKS.sub(" ", text or "")
    return NOT_WORD.sub(" ", text.replace("_", " ")).strip().lower()


def label_words(text: str) -> list[str]:
    cleaned = clean_label(text)
    return cleaned.split() if cleaned else []
