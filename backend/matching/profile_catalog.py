"""Loads the list of facts the profile can hold, with the wordings that point at each."""
import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from normalization.label_normalize import label_words

CATALOG_FILE = Path(__file__).parents[1] / "normalization" / "alias_maps" / "profile_fields.json"


@dataclass(frozen=True)
class Wording:
    words: tuple[str, ...]
    whole_label: bool  # written with a leading "="
    any_length: bool  # a "phrase": applies to long questions too


@dataclass(frozen=True)
class CatalogField:
    key: str
    label: str
    group: str
    type: str
    derived: bool
    autocomplete: tuple[str, ...]
    wordings: tuple[Wording, ...] = field(default=())


def _wordings(entry: dict) -> tuple[Wording, ...]:
    found = []
    for name, any_length in (("labels", False), ("phrases", True)):
        for text in entry.get(name, []):
            whole = text.startswith("=")
            found.append(Wording(tuple(label_words(text.lstrip("="))), whole, any_length))
    return tuple(found)


@lru_cache
def catalog() -> tuple[CatalogField, ...]:
    entries = json.loads(CATALOG_FILE.read_text(encoding="utf8"))["fields"]
    return tuple(
        CatalogField(
            key=e["key"], label=e["label"], group=e["group"], type=e["type"],
            derived=e.get("derived", False), autocomplete=tuple(e.get("autocomplete", [])),
            wordings=_wordings(e),
        )
        for e in entries
    )


def catalog_label(key: str) -> str:
    return next((f.label for f in catalog() if f.key == key), key)
