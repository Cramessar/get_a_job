"""Finds a saved answer for a question. Exact wording fills; similar wording only suggests."""
from normalization.label_normalize import clean_label, label_words

SIMILAR_ENOUGH = 0.6
FILLER = {"a", "an", "the", "of", "to", "in", "for", "you", "your", "do", "are", "is", "please", "we", "us", "our"}


def exact_answer(question: str, answers: list[dict]) -> dict | None:
    wanted = clean_label(question)
    if not wanted:
        return None
    return next((a for a in answers if a["question_norm"] == wanted), None)


def similar_answer(question: str, answers: list[dict]) -> dict | None:
    """The closest saved answer by shared words. Never filled automatically:
    'authorized to work' and 'require sponsorship' questions share most of their words."""
    asked = set(label_words(question)) - FILLER
    if len(asked) < 2:
        return None
    best, best_score = None, 0.0
    for answer in answers:
        saved = set(answer["question_norm"].split()) - FILLER
        if not saved:
            continue
        score = len(asked & saved) / len(asked | saved)
        if score > best_score:
            best, best_score = answer, score
    return best if best_score >= SIMILAR_ENOUGH else None
