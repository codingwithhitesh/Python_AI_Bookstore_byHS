from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.ai_service import chat_with_customer, general_chat

router = APIRouter(prefix="", tags=["AI Assistant"])


@router.get("/GeneralChat")
def general_assistant(msg: str = Query(..., min_length=1)):
    return {"answer": general_chat(msg)}


@router.get("/customer/{user_id}/askAi")
def customer_assistant(
    user_id: int,
    msg: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    return {"answer": chat_with_customer(db, user_id, msg)}
