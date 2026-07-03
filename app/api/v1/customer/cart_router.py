from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db

from app.schemas.cart_schema import (
    AddToCartSchema,
    UpdateQuantitySchema,
    ApplyCouponSchema
)

from app.services.cart_service import CartService


router = APIRouter(
    prefix="/customer",
    tags=["Cart"]
)


# =====================================================
# GET CART
# =====================================================

@router.get("/cart")
async def get_cart(
    customer_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    return await CartService.get_cart(
        db,
        customer_id
    )


# =====================================================
# ADD TO CART
# =====================================================

@router.post("/cart/add")
async def add_to_cart(
    payload: AddToCartSchema,
    db: AsyncSession = Depends(get_db)
):
    return await CartService.add_to_cart(
        db,
        payload
    )


# =====================================================
# UPDATE QUANTITY
# =====================================================

@router.put("/cart/items/{cart_item_id}/quantity")
async def update_quantity(
    cart_item_id: UUID,
    payload: UpdateQuantitySchema,
    db: AsyncSession = Depends(get_db)
):
    item = await CartService.update_quantity(
        db,
        cart_item_id,
        payload.quantity
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    return item


# =====================================================
# REMOVE ITEM
# =====================================================

@router.delete("/cart/items/{cart_item_id}")
async def remove_item(
    cart_item_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    item = await CartService.remove_item(
        db,
        cart_item_id
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    return item


# =====================================================
# APPLY COUPON
# =====================================================

@router.post("/cart/apply-coupon")
async def apply_coupon(
    payload: ApplyCouponSchema,
    db: AsyncSession = Depends(get_db)
):
    return await CartService.apply_coupon(
        db,
        payload
    )