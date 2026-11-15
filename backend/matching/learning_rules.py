"""Decides where a manually entered answer belongs; never infers an unprovided value."""
import json
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from database import answers_database, profile_database
from matching.label_match import key_for_autocomplete, key_for_label
from matching.profile_catalog import catalog
from normalization.label_normalize import clean_label

RULES = json.loads((Path(__file__).parents[1] / 'normalization/alias_maps/learning_rules.json').read_text())


def private_field(field):
    metadata = clean_label(' '.join([field.label, field.html_name, field.html_id, field.autocomplete, field.input_type]))
    return any(word in metadata for word in RULES['private_fields'])


def remember_field(field, application_id, url, *, source=None, site_key=None):
    if field.kind == "combobox" and not field.choice_confirmed:
        return None
    value = field.current_value.strip()
    if field.kind == 'checkbox_group' and not value:
        value = RULES['empty_group_answer']
    if field.kind == 'checkbox':
        value = 'Yes' if value else 'No'
    if field.kind == 'file' or not field.label.strip() or not value or private_field(field):
        return None
    # Keep URLs useful for provenance without retaining tokens or query-string personal data.
    parts = urlsplit(url)
    safe_url = urlunsplit((parts.scheme, parts.netloc.rsplit('@', 1)[-1], parts.path, '', ''))
    host = parts.hostname or 'the page'
    key = site_key or key_for_autocomplete(field.autocomplete) or key_for_label(field.label)
    label = clean_label(field.label)
    scoped = bool(field.context_key) or key in RULES['application_profile_keys'] or label in RULES['application_labels'] \
        or any(phrase in label for phrase in RULES['application_phrases'])
    stored = {entry.key for entry in catalog() if not entry.derived}
    if key in stored and not scoped:
        changed = profile_database.all_facts().get(key) != value
        profile_database.save_facts({key: value})
        return {'question': field.label, 'destination': 'Profile', 'changed': changed}
    scope = f'application:{application_id}' if scoped else ''
    previous = next((a for a in answers_database.list_answers() if a['question_norm'] == label
                     and a['scope'] == scope and a['context_key'] == field.context_key), None)
    changed = previous is None or previous['answer'] != value
    if changed:
        answers_database.save_answer(field.label, value, source or f'Automatically learned on {host}',
                                     scope=scope, context_key=field.context_key, source_url=safe_url)
    return {'question': field.label, 'destination': 'This application' if scope else 'Saved answers', 'changed': changed}
