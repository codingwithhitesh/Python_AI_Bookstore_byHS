from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.book import BookCreate, BookOut
from app.services import book_service

router = APIRouter(prefix="/books", tags=["Books"])


@router.post("/", response_model=BookOut, status_code=201)
def create_book(data: BookCreate, db: Session = Depends(get_db)):
    return book_service.create_book(db, data)


@router.get("/", response_model=list[BookOut])
def get_books(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return book_service.list_books(db, page, size)


@router.get("/search", response_model=list[BookOut])
def search_books(name: str, db: Session = Depends(get_db)):
    return book_service.search_books(db, name)


@router.get("/{book_id}", response_model=BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)):
    return book_service.get_book(db, book_id)


@router.put("/{book_id}", response_model=BookOut)
def update_book(book_id: int, data: BookCreate, db: Session = Depends(get_db)):
    return book_service.update_book(db, book_id, data)


@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book_service.delete_book(db, book_id)
    return {"message": "Book deleted"}
