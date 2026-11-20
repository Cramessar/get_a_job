"""What the browser extension sends: the fields it read on a page, and how filling them went."""
from typing import Literal

from pydantic import BaseModel, Field

from models.field_models import PageField


class ExtensionField(PageField):
    frame_id: int = 0  # which frame of the tab the field is in; the extension fills it there
    frame_url: str = ""


class PlanRequest(BaseModel):
    url: str = Field(max_length=4000)
    title: str = Field(default="", max_length=500)
    application_id: int | None = None  # the application this tab was already filling, if any
    fields: list[ExtensionField] = Field(max_length=500)


class Outcome(BaseModel):
    field_id: str
    worked: bool
    note: str = Field(default="", max_length=300)


class OutcomesRequest(BaseModel):
    application_id: int
    outcomes: list[Outcome] = Field(max_length=500)
    # When the values were the owner's own answers: what they were, and the fields, so they can be saved.
    answered: dict[str, str] = Field(default_factory=dict, max_length=500)
    source: Literal["typed", "accepted"] = "typed"
    url: str = Field(default="", max_length=4000)
    fields: list[ExtensionField] = Field(default_factory=list, max_length=500)


class LearnRequest(BaseModel):
    application_id: int
    url: str = Field(max_length=4000)
    fields: list[ExtensionField] = Field(max_length=500)


class ScanRequest(BaseModel):
    """The fields on the page right now, for an application the extension already filled once."""
    application_id: int
    url: str = Field(max_length=4000)
    fields: list[ExtensionField] = Field(max_length=500)


class DraftRequest(BaseModel):
    application_id: int
    field: ExtensionField


class AnswerRequest(ScanRequest):
    answers: dict[str, str] = Field(max_length=500)  # field_id -> what the owner typed or accepted


class SubmittedRequest(BaseModel):
    application_id: int
