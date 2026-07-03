from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.cart import Cart


class CartRepository:

    @staticmethod
    async def get_cart(
        db: AsyncSession,
        customer_id: UUID
    ):
        result = await db.execute(
            select(Cart).where(
                Cart.customer_id == customer_id,
                Cart.is_active == True
            )
        )

        return result.scalars().all()

    @staticmethod
    async def get_cart_item(
        db: AsyncSession,
        cart_item_id: UUID
    ):
        result = await db.execute(
            select(Cart).where(
                Cart.id == cart_item_id
            )
        )

        return result.scalar_one_or_none()

    @staticmethod
    async def add_to_cart(
        db: AsyncSession,
        cart: Cart
    ):
        db.add(cart)

        await db.commit()

        await db.refresh(cart)

        return cart

    @staticmethod
    async def update_cart_item(
        db: AsyncSession,
        cart: Cart
    ):
        await db.commit()

        await db.refresh(cart)

        return cart

    @staticmethod
    async def delete_cart_item(
        db: AsyncSession,
        cart: Cart
    ):
        await db.delete(cart)

        await db.commit()

    @staticmethod
    async def remove_coupon(
        db: AsyncSession,
        customer_id: UUID
    ):
        result = await db.execute(
            select(Cart).where(
                Cart.customer_id == customer_id,
                Cart.is_active == True
            )
        )

        carts = result.scalars().all()

        for item in carts:
            item.coupon_code = None

        await db.commit()

        return {
            "message": "Coupon removed successfully"
        }

    @staticmethod
    async def cart_summary(
        db: AsyncSession,
        customer_id: UUID
    ):
        result = await db.execute(
            select(Cart).where(
                Cart.customer_id == customer_id,
                Cart.is_active == True
            )
        )

        carts = result.scalars().all()

        subtotal = sum(item.total_price for item in carts)
        delivery_fee = 0.0
        tax = subtotal * 0.05
        total = subtotal + tax + delivery_fee

        return {
            "subtotal": subtotal,
            "delivery_fee": delivery_fee,
            "tax": round(tax, 2),
            "total": round(total, 2)
        }