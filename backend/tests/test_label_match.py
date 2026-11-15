import pytest

from matching.label_match import key_for_autocomplete, key_for_label
from normalization.label_normalize import clean_label


@pytest.mark.parametrize("label,key", [
    ("First Name *", "first_name"),
    ("Preferred First Name", "preferred_name"),
    ("Email address", "email"),
    ("E-mail", "email"),
    ("Full name✱", "full_name"),
    ("Name", "full_name"),
    ("LinkedIn Profile", "linkedin"),
    ("City, State", "location"),
    ("Current location ✱", "location"),
    ("What is your current country of residence?*", "country"),
    ("What's the name you'd prefer us to use throughout the interview process?", "preferred_name"),
    ("Are you legally authorized to work in the country for which you are applying?", "work_authorized"),
    ("Will you now or in the future require sponsorship for employment visa status (e.g., H-1B, etc.)?", "needs_sponsorship"),
    ("Veteran Status", "veteran_status"),
    ("Are you Hispanic/Latino?", "hispanic_latino"),
])
def test_label_points_at_the_right_fact(label, key):
    assert key_for_label(label) == key


@pytest.mark.parametrize("label", [
    "Company name you are applying to and your name",
    "How did you first get interested in LinkedIn as a product, and why?",
    "How many years of experience do you have with Python?",
    "Are you authorized to work in the US without sponsorship?",
    "Phone country",
    "Have you previously worked at or consulted for us?",
    "",
])
def test_unclear_labels_are_not_guessed(label):
    assert key_for_label(label) is None


def test_autocomplete_hint():
    assert key_for_autocomplete("given-name") == "first_name"
    assert key_for_autocomplete("section-a family-name") == "last_name"
    assert key_for_autocomplete("off") is None


def test_clean_label():
    assert clean_label("  First_Name (required) * ") == "first name"
