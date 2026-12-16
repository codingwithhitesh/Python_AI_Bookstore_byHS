from pydantic import BaseModel, ConfigDict, Field
from app.models.entities import BookCategory


class BookCreate(BaseModel):
    book_name: str = Field(min_length=3, max_length=50)
    writer_name: str = Field(min_length=3, max_length=20)
    selling_price: int = Field(ge=0)
    stock_quantity: int = Field(ge=0)
    category: BookCategory


class BookUpdate(BookCreate):
    pass


class BookOut(BookCreate):
    book_id: int
    model_config = ConfigDict(from_attributes=True)
