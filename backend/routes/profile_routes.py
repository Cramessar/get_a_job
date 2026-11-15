"""Endpoints for the Profile tab."""
from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

from database import profile_database
from matching.profile_catalog import catalog
from models.resume_models import SchoolEntry, WorkEntry

router = APIRouter(prefix="/api/profile")


@router.get("")
def read_profile():
    boxes = [{"key": f.key, "label": f.label, "group": f.group, "type": f.type} for f in catalog() if not f.derived]
    return {"catalog": boxes, "facts": profile_database.all_facts(),
            "work_history": profile_database.list_entries("work_history"),
            "education": profile_database.list_entries("education")}


@router.put("/facts")
def save_facts(facts: dict[str, str]):
    known = {f.key for f in catalog() if not f.derived}
    profile_database.save_facts({key: value for key, value in facts.items() if key in known})
    return profile_database.all_facts()


@router.post("/{table}")
def add_entry(table: str, values: dict):
    return _entries(table, lambda: profile_database.save_entry(table, _validated(table, values)))


@router.put("/{table}/{entry_id}")
def change_entry(table: str, entry_id: int, values: dict):
    return _entries(table, lambda: profile_database.save_entry(table, _validated(table, values), entry_id))


@router.delete("/{table}/{entry_id}")
def remove_entry(table: str, entry_id: int):
    return _entries(table, lambda: profile_database.delete_entry(table, entry_id))


def _entries(table: str, change):
    try:
        change()
        return profile_database.list_entries(table)
    except ValueError as error:
        raise HTTPException(404, str(error)) from error


def _validated(table: str, values: dict) -> dict:
    model = {"work_history": WorkEntry, "education": SchoolEntry}.get(table)
    if model is None:
        raise ValueError(f"Unknown profile list: {table}")
    try:
        return model.model_validate(values).model_dump(exclude={"source"})
    except ValidationError as error:
        raise HTTPException(422, "Check your entry. Dates must be YYYY or YYYY-MM, with the end on or after the start.") from error
