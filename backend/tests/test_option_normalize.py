from normalization.option_normalize import match_option


def test_exact_and_synonym():
    assert match_option("Yes", ["Select...", "Yes", "No"]) == 1
    assert match_option("United States", ["Canada", "United States of America"]) == 1
    assert match_option("Decline to answer", ["Male", "Female", "I don't wish to answer"]) == 2


def test_choice_that_starts_with_the_answer():
    assert match_option("yes", ["Yes, I consent", "No, I do not consent"]) == 0
    assert match_option("No", ["Yes, I consent", "No, I do not consent"]) == 1


def test_no_guess_when_several_or_none_fit():
    assert match_option("Other", ["Other (school not listed)", "Other (please describe)"]) is None
    assert match_option("Maybe", ["Yes", "No"]) is None
    assert match_option("", ["Yes", "No"]) is None
