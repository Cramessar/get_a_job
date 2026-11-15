"""Endpoints for the Documents tab."""
from fastapi import APIRouter, Form, HTTPException, UploadFile

from database import documents_database

router = APIRouter(prefix="/api/documents")
LARGEST_FILE = 15 * 1024 * 1024


@router.get("")
def read_documents():
    return documents_database.list_documents()


@router.post("")
async def add_document(file: UploadFile, kind: str = Form(...)):
    content = await file.read()
    if not content or len(content) > LARGEST_FILE:
        raise HTTPException(400, "The file is empty or larger than 15 MB.")
    try:
        documents_database.save_document(kind, file.filename or "document", content)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    return documents_database.list_documents()


@router.post("/{document_id}/default")
def make_default(document_id: int):
    documents_database.set_default(document_id)
    return documents_database.list_documents()


@router.delete("/{document_id}")
def remove_document(document_id: int):
    documents_database.delete_document(document_id)
    return documents_database.list_documents()
