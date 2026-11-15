"""Picks which choice in a dropdown or radio group means the same as a saved answer."""
import json
from functools import lru_cache
from pathlib import Path

from normalization.label_normalize import clean_label

SYNONYMS_FILE = Path(__file__).parent / "alias_maps" / "option_synonyms.json"


@lru_cache
def synonym_groups() -> list[set[str]]:
    groups = json.loads(SYNONYMS_FILE.read_text(encoding="utf8"))["groups"]
    return [{clean_label(word) for word in group} for group in groups]


def same_meaning(wanted: str) -> set[str]:
    cleaned = clean_label(wanted)
    found = {cleaned}
    for group in synonym_groups():
        if cleaned in group:
            found |= group
    return found


def match_option(wanted: str, options: list[str]) -> int | None:
    """Position of the one choice that matches, or None when none or several do."""
    if not clean_label(wanted):
        return None
    wordings = same_meaning(wanted)
    cleaned = [clean_label(option) for option in options]
    exact = [i for i, option in enumerate(cleaned) if option in wordings]
    if exact:
        return exact[0]
    for test in (_starts_with, _contains_words):
        hits = [i for i, option in enumerate(cleaned) if option and any(test(option, w) for w in wordings)]
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            return None
    return None


def _starts_with(option: str, wording: str) -> bool:
    return option.startswith(wording + " ")


def _contains_words(option: str, wording: str) -> bool:
    return f" {wording} " in f" {option} "
