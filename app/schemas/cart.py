from pydantic import BaseModel, Field, ConfigDict


class CartAddRequest(BaseModel):
    book_id: int = Field(gt=0)
    user_id: int = Field(gt=0)
    quantity: int = Field(ge=1)


class CartItemOut(BaseModel):
    item_id: int
    book_id: int
    quantity: int
    model_config = ConfigDict(from_attributes=True)


class CartOut(BaseModel):
    cart_id: int
    cart_value: int
    user_id: int
    items: list[CartItemOut]
    model_config = ConfigDict(from_attributes=True)


class OrderOut(BaseModel):
    order_id: int
    order_amount: int
    user_id: int
    cart_id: int
    model_config = ConfigDict(from_attributes=True)
