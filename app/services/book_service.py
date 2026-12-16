from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.entities import Book
from app.schemas.book import BookCreate


def create_book(db: Session, data: BookCreate) -> Book:
    book = Book(**data.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


def get_book(db: Session, book_id: int) -> Book:
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    return book


def list_books(db: Session, page: int = 1, size: int = 10):
    statement = select(Book).order_by(Book.book_id).offset((page - 1) * size).limit(size)
    return list(db.scalars(statement).all())


def search_books(db: Session, name: str):
    statement = select(Book).where(Book.book_name.ilike(f"%{name}%"))
    return list(db.scalars(statement).all())


def update_book(db: Session, book_id: int, data: BookCreate) -> Book:
    book = get_book(db, book_id)
    for key, value in data.model_dump().items():
        setattr(book, key, value)
    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book_id: int):
    book = get_book(db, book_id)
    db.delete(book)
    db.commit()
