"""Decides where a manually entered answer belongs; never infers an unprovided value."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from database import answers_database, profile_database
from matching.label_match import key_for_autocomplete, key_for_label
from matching.profile_catalog import catalog
from normalization.label_normalize import clean_label

RULES = json.loads((Path(__file__).parents[1] / 'normalization/alias_maps/learning_rules.json').read_text())


def private_field(field):
    # Whole words only: "businessName" is not an "ssn" field. camelCase names are split into words first.
    raw = ' '.join([field.label, field.html_name, field.html_id, field.autocomplete, field.input_type])
    metadata = f" {clean_label(re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', raw))} "
    return any(f' {word} ' in metadata for word in RULES['private_fields'])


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
    stored = {entry.key: entry.group for entry in catalog() if not entry.derived}
    kept_profile = None
    if key in stored and not scoped:
        # Profile fills every later application, so an edit seen on one page may add to it but never
        # replace it: the edit could be a referee's name or a sign-in email. Sensitive groups are
        # saved to Profile only when the owner types them in the app.
        current = profile_database.all_facts().get(key)
        watched = source is None
        if current == value:
            return {'question': field.label, 'destination': 'Profile', 'changed': False}
        if not current and not (watched and stored[key] in RULES['profile_groups_never_learned_by_watching']):
            profile_database.save_facts({key: value})
            return {'question': field.label, 'destination': 'Profile', 'changed': True}
        kept_profile, scoped = current, True
    scope = f'application:{application_id}' if scoped else ''
    previous = next((a for a in answers_database.list_answers() if a['question_norm'] == label
                     and a['scope'] == scope and a['context_key'] == field.context_key), None)
    changed = previous is None or previous['answer'] != value
    if changed:
        answers_database.save_answer(field.label, value, source or f'Automatically learned on {host}',
                                     scope=scope, context_key=field.context_key, source_url=safe_url)
    result = {'question': field.label, 'destination': 'This application' if scope else 'Saved answers', 'changed': changed}
    if kept_profile:
        result['kept_profile'] = kept_profile
    return result
