from matching.answer_match import exact_answer, similar_answer
from normalization.label_normalize import clean_label


def saved(question, answer):
    return {"question": question, "question_norm": clean_label(question), "answer": answer}


ANSWERS = [
    saved("Are you legally authorized to work in the United States?", "Yes"),
    saved("Why do you want to work here?", "Because of the mission."),
]


def test_exact_wording_ignores_case_and_punctuation():
    assert exact_answer("are you legally authorized to work in the united states", ANSWERS)["answer"] == "Yes"


def test_similar_wording_is_offered():
    assert similar_answer("Are you legally authorized to work in the United States of America?", ANSWERS)["answer"] == "Yes"


def test_unrelated_question_gets_nothing():
    assert exact_answer("Do you require sponsorship?", ANSWERS) is None
    assert similar_answer("Do you require sponsorship?", ANSWERS) is None
