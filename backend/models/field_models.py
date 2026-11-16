"""The shape of a form field read from a page, and of what the app did with it."""
from typing import Literal

from pydantic import BaseModel

FieldKind = Literal["text", "textarea", "select", "radio", "checkbox", "checkbox_group", "file", "combobox"]
# filled: the app put a saved value in.   kept: the field already had a value, left alone.
# blank: nothing saved for this field.     check: the app could not be sure; look at it.
FillStatus = Literal["filled", "kept", "blank", "check"]


class FieldOption(BaseModel):
    option_id: str = ""  # radio and checkbox: the tag on that input. select: the option's position.
    label: str = ""
    value: str = ""
    selected: bool = False


class PageField(BaseModel):
    field_id: str
    kind: FieldKind
    input_type: str = ""
    label: str = ""
    html_id: str = ""
    html_name: str = ""
    autocomplete: str = ""
    choice_confirmed: bool = True
    context_key: str = ""  # disambiguates repeated labels on the same application page
    required: bool = False
    current_value: str = ""
    options: list[FieldOption] = []


class Suggestion(BaseModel):
    question: str
    answer: str


class Proposal(BaseModel):
    """An answer the AI assistant proposed for a blank field. Shown for the owner to accept; never filled by itself."""
    value: str
    based_on: list[str] = []
    unbacked_figures: list[str] = []
    kind: Literal["fact", "choice", "written"] = "fact"
    look_first: bool = False  # not accepted by "Accept all": the owner must look at this one


class FillDecision(BaseModel):
    field_id: str
    label: str
    kind: FieldKind
    required: bool = False
    status: FillStatus
    value: str = ""
    source: str = ""
    note: str = ""
    profile_key: str = ""
    suggestion: Suggestion | None = None
    proposal: Proposal | None = None
