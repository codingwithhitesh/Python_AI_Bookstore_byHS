from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.entities import User, Book, Cart, CartItem, Order


def add_to_cart(db: Session, user_id: int, book_id: int, quantity: int) -> Cart:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    if book.stock_quantity < quantity:
        raise HTTPException(status_code=400, detail="Insufficient book stock")

    cart = db.scalar(select(Cart).where(Cart.user_id == user_id))
    if cart is None:
        cart = Cart(user_id=user_id, cart_value=0)
        db.add(cart)
        db.flush()

    item = db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.cart_id,
            CartItem.book_id == book_id
        )
    )

    if item:
        item.quantity += quantity
    else:
        item = CartItem(cart_id=cart.cart_id, book_id=book_id, quantity=quantity)
        db.add(item)

    cart.cart_value += book.selling_price * quantity
    db.commit()

    return db.scalar(
        select(Cart).options(selectinload(Cart.items)).where(Cart.cart_id == cart.cart_id)
    )


def place_order(db: Session, cart_id: int) -> Order:
    cart = db.scalar(
        select(Cart).options(selectinload(Cart.items)).where(Cart.cart_id == cart_id)
    )
    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")
    if cart.cart_value <= 0 or not cart.items:
        raise HTTPException(status_code=400, detail="Cannot place order: cart is empty")

    # Decrease stock at checkout; this is an intentional business-rule improvement.
    for item in cart.items:
        book = db.get(Book, item.book_id)
        if book is None or book.stock_quantity < item.quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock at checkout")
        book.stock_quantity -= item.quantity

    order = Order(
        order_amount=cart.cart_value,
        user_id=cart.user_id,
        cart_id=cart.cart_id
    )
    db.add(order)

    # Clear the cart items and reset total after creating the order.
    cart.items.clear()
    cart.cart_value = 0
    db.commit()
    db.refresh(order)
    return order
