"""Decides which profile fact a form label is asking for. Pure: text in, key out."""
from matching.profile_catalog import Wording, catalog
from normalization.label_normalize import label_words

SHORT_LABEL_WORDS = 6


def key_for_autocomplete(hint: str) -> str | None:
    tokens = (hint or "").lower().split()
    for entry in catalog():
        if any(token in entry.autocomplete for token in tokens):
            return entry.key
    return None


def key_for_label(label: str) -> str | None:
    """The fact this label asks for, or None when no wording fits or two facts both fit."""
    words = label_words(label)
    if not words:
        return None
    hits = []  # (length, start, end, key)
    for entry in catalog():
        for wording in entry.wordings:
            start = _find(words, wording)
            if start is not None:
                hits.append((len(wording.words), start, start + len(wording.words), entry.key))
    if not hits:
        return None
    hits.sort(key=lambda hit: -hit[0])
    length, start, end, key = hits[0]
    for other_length, other_start, other_end, other_key in hits[1:]:
        if other_key == key:
            continue
        overlaps = other_start < end and start < other_end
        if not overlaps or other_length == length:
            return None  # two different facts fit: do not guess
    return key


def _find(words: list[str], wording: Wording) -> int | None:
    size = len(wording.words)
    if wording.whole_label:
        return 0 if tuple(words) == wording.words else None
    if not wording.any_length and len(words) > SHORT_LABEL_WORDS:
        return None
    for start in range(len(words) - size + 1):
        if tuple(words[start:start + size]) == wording.words:
            return start
    return None
