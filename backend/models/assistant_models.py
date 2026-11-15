"""Shapes shared by every AI assistant connection."""
from dataclasses import dataclass

from pydantic import BaseModel, Field


class AssistantUnavailable(Exception):
    """Raised with a plain-language reason when the chosen assistant cannot be reached or will not answer."""


@dataclass
class Reply:
    text: str
    content: object  # the reply in the form this assistant wants back if a correction is needed
    model: str


class ConnectionIn(BaseModel):
    """What the AI assistant tab saves. A key left out is kept as it is; an empty key removes it."""
    api_key: str | None = Field(default=None, max_length=500)
    model: str = Field(default="", max_length=200)
    address: str = Field(default="", max_length=500)
