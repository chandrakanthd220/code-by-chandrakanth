from uuid import UUID

from pydantic import BaseModel, Field



# ADD TO CART

class AddToCartSchema(BaseModel):
    customer_id: UUID
    menu_item_id: UUID
    quantity: int = Field(default=1, ge=1)



# UPDATE QUANTITY


class UpdateQuantitySchema(BaseModel):
    quantity: int = Field(..., ge=1)


# APPLY COUPON

class ApplyCouponSchema(BaseModel):
    customer_id: UUID
    coupon_code: str


# CART RESPONSE

class CartItemResponse(BaseModel):
    id: UUID
    menu_item_id: UUID
    quantity: int
    unit_price: float
    total_price: float

    class Config:
        from_attributes = True


# CART SUMMARY

class CartSummaryResponse(BaseModel):
    subtotal: float
    delivery_fee: float
    tax: float
    total: float

    class Config:
        from_attributes = True