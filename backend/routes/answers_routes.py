"""Endpoints for the Answers tab."""
from fastapi import APIRouter, HTTPException

from database import answers_database
from models.vault_models import AnswerIn

router = APIRouter(prefix="/api/answers")


@router.get("")
def read_answers():
    return answers_database.list_answers()


@router.post("")
def save_answer(body: AnswerIn):
    try:
        answers_database.save_answer(body.question, body.answer)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    return answers_database.list_answers()


@router.delete("/{answer_id}")
def remove_answer(answer_id: int):
    answers_database.delete_answer(answer_id)
    return answers_database.list_answers()


@router.put("/{answer_id}")
def update_answer(answer_id: int, body: AnswerIn):
    try:
        answers_database.update_answer(answer_id, body.question, body.answer)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except KeyError as error:
        raise HTTPException(404, str(error.args[0])) from error
    return answers_database.list_answers()
