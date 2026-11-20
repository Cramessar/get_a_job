"""Progress is independent of completeness: optional details may be left blank."""
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from database import setup_database

Step = Literal["resume", "basics", "experience", "preferences", "answers", "browser", "review"]
router = APIRouter(prefix="/api/setup")


class SetupUpdate(BaseModel):
    current_step: Step | None = None
    reviewed_step: Step | None = None
    status: Literal["reviewed", "skipped"] = "reviewed"


@router.get("")
def read_setup():
    return setup_database.read_setup()


@router.put("")
def save_setup(update: SetupUpdate):
    return setup_database.save_setup(update)
