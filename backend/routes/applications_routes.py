"""Endpoints for the Applications tab (the tracker)."""
from fastapi import APIRouter, HTTPException

from database import applications_database
from models.vault_models import ApplicationUpdate

router = APIRouter(prefix="/api/applications")


@router.get("")
def read_applications():
    return {"statuses": applications_database.STATUSES, "applications": applications_database.list_applications()}


@router.patch("/{application_id}")
def change_application(application_id: int, body: ApplicationUpdate):
    try:
        updated = applications_database.update_application(application_id, body.model_dump())
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    if updated is None:
        raise HTTPException(404, "That application is not in the tracker.")
    return updated


@router.delete("/{application_id}")
def remove_application(application_id: int):
    applications_database.delete_application(application_id)
    return {"removed": application_id}
