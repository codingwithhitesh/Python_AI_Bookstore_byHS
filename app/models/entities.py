from datetime import datetime
from enum import Enum

from sqlalchemy import (
    String, Integer, ForeignKey, Enum as SqlEnum,
    DateTime, Text, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Gender(str, Enum):
    MALE = "MALE"
    FEMALE = "FEMALE"
    NOT_SPECIFIED = "NOT_SPECIFIED"


class UserStatus(str, Enum):
    STUDENT = "STUDENT"
    PROFESSIONAL = "PROFESSIONAL"
    HOMEMAKER = "HOMEMAKER"


class BookCategory(str, Enum):
    SCIENCE = "Science"
    FINANCE = "Finance"
    ARTS = "Arts"
    KIDS = "Kids"
    NOVEL = "Novel"


class User(Base):
    __tablename__ = "store_users"

    user_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_name: Mapped[str] = mapped_column(String(20), nullable=False)
    gender: Mapped[Gender] = mapped_column(SqlEnum(Gender), default=Gender.NOT_SPECIFIED)
    user_status: Mapped[UserStatus] = mapped_column(SqlEnum(UserStatus), default=UserStatus.STUDENT)

    cart: Mapped["Cart | None"] = relationship(back_populates="user", uselist=False)
    orders: Mapped[list["Order"]] = relationship(back_populates="user")


class Book(Base):
    __tablename__ = "books"

    book_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    book_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    writer_name: Mapped[str] = mapped_column(String(20), nullable=False)
    selling_price: Mapped[int] = mapped_column(Integer, nullable=False)
    stock_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    category: Mapped[BookCategory] = mapped_column(SqlEnum(BookCategory), nullable=False)

    cart_items: Mapped[list["CartItem"]] = relationship(back_populates="book")


class Cart(Base):
    __tablename__ = "carts"

    cart_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    cart_value: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("store_users.user_id"), unique=True)

    user: Mapped["User"] = relationship(back_populates="cart")
    items: Mapped[list["CartItem"]] = relationship(
        back_populates="cart", cascade="all, delete-orphan"
    )
    orders: Mapped[list["Order"]] = relationship(back_populates="cart")


class CartItem(Base):
    __tablename__ = "cart_items"
    __table_args__ = (UniqueConstraint("cart_id", "book_id", name="uq_cart_book"),)

    item_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.book_id"))
    cart_id: Mapped[int] = mapped_column(ForeignKey("carts.cart_id"))
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    book: Mapped["Book"] = relationship(back_populates="cart_items")
    cart: Mapped["Cart"] = relationship(back_populates="items")


class Order(Base):
    __tablename__ = "book_orders"

    order_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    order_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("store_users.user_id"))
    cart_id: Mapped[int] = mapped_column(ForeignKey("carts.cart_id"))

    user: Mapped["User"] = relationship(back_populates="orders")
    cart: Mapped["Cart"] = relationship(back_populates="orders")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    sender: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
