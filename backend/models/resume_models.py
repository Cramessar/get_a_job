"""Validated, reviewed resume data. Year-only dates are accepted without invented months."""
from typing import Annotated

from pydantic import BaseModel, Field, model_validator

Date = Annotated[str, Field(pattern=r"^(?:(?:19|20)\d{2}(?:-(?:0[1-9]|1[0-2]))?)?$", max_length=7)]
Text = Annotated[str, Field(max_length=10000)]


class DatedEntry(BaseModel):
    start_date: Date = ""
    end_date: Date = ""
    source: Text = ""

    @model_validator(mode="after")
    def dates_in_order(self):
        if self.start_date and self.end_date and self.start_date[:4] > self.end_date[:4]:
            raise ValueError("End year must not be before start year.")
        if len(self.start_date) == len(self.end_date) == 7 and self.start_date > self.end_date:
            raise ValueError("End month must not be before start month.")
        return self


class WorkEntry(DatedEntry):
    company: Text = ""
    title: Text = ""
    location: Text = ""
    is_current: bool = False
    description: Text = ""

    @model_validator(mode="after")
    def current_has_no_end(self):
        if self.is_current:
            self.end_date = ""
        return self


class SchoolEntry(DatedEntry):
    school: Text = ""
    degree: Text = ""
    field_of_study: Text = ""
    grade: Text = ""


class ResumeImport(BaseModel):
    facts: dict[str, Text] = Field(default_factory=dict, max_length=100)
    work_history: list[WorkEntry] = Field(default_factory=list, max_length=50)
    education: list[SchoolEntry] = Field(default_factory=list, max_length=50)
