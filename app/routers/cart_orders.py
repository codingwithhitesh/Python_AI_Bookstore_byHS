from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.cart import CartAddRequest, CartOut, OrderOut
from app.services.cart_order_service import add_to_cart, place_order

router = APIRouter(prefix="/store", tags=["Cart and Orders"])


@router.post("/cart/items", response_model=CartOut)
def add_book_to_cart(data: CartAddRequest, db: Session = Depends(get_db)):
    return add_to_cart(db, data.user_id, data.book_id, data.quantity)


@router.post("/orders/{cart_id}", response_model=OrderOut)
def create_order(cart_id: int, db: Session = Depends(get_db)):
    return place_order(db, cart_id)
