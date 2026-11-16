"""What the browser extension sends: the fields it read on a page, and how filling them went."""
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


class LearnRequest(BaseModel):
    application_id: int
    url: str = Field(max_length=4000)
    fields: list[ExtensionField] = Field(max_length=500)
