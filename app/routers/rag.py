from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.services.rag_service import ask_policy_question, ingest_pdfs

router = APIRouter(prefix="/rag", tags=["RAG / PDF Assistant"])


class RagQuestion(BaseModel):
    question: str = Field(min_length=1)


@router.post("/ingest")
def ingest_documents():
    count = ingest_pdfs()
    return {"message": "PDF ingestion finished", "chunks_added": count}


@router.post("/ask")
def ask_from_documents(data: RagQuestion):
    return {"answer": ask_policy_question(data.question)}
