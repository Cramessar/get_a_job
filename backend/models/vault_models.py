"""The shapes the website sends when it saves something to the vault or the tracker."""
from pydantic import BaseModel


class AnswerIn(BaseModel):
    question: str
    answer: str


class ApplicationUpdate(BaseModel):
    company: str | None = None
    role: str | None = None
    status: str | None = None
    notes: str | None = None


class OpenRequest(BaseModel):
    url: str


class FieldAnswer(BaseModel):
    field_id: str
    answer: str
    save: bool = True


class PostingIn(BaseModel):
    posting_text: str
    letter_notes: str = ""


class LetterEdit(BaseModel):
    salutation: str
    paragraphs: list[str]
    closing: str
    signature: str
