from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.cart import Cart
from app.models.menu_item import MenuItem

from app.repositories.cart_repository import CartRepository


class CartService:

    @staticmethod
    async def get_cart(
        db: AsyncSession,
        customer_id: UUID
    ):
        return await CartRepository.get_cart(
            db,
            customer_id
        )

    @staticmethod
    async def add_to_cart(
        db: AsyncSession,
        payload
    ):
        menu_item = await db.get(
            MenuItem,
            payload.menu_item_id
        )

        if not menu_item:
            return {
                "message": "Menu item not found"
            }

        cart = Cart(
            customer_id=payload.customer_id,
            menu_item_id=payload.menu_item_id,
            quantity=payload.quantity,
            unit_price=menu_item.base_price,
            total_price=menu_item.base_price * payload.quantity
        )

        return await CartRepository.add_to_cart(
            db,
            cart
        )

    @staticmethod
    async def update_quantity(
        db: AsyncSession,
        cart_item_id: UUID,
        quantity: int
    ):
        cart = await CartRepository.get_cart_item(
            db,
            cart_item_id
        )

        if not cart:
            return None

        cart.quantity = quantity
        cart.total_price = cart.unit_price * quantity

        return await CartRepository.update_cart_item(
            db,
            cart
        )

    @staticmethod
    async def remove_item(
        db: AsyncSession,
        cart_item_id: UUID
    ):
        cart = await CartRepository.get_cart_item(
            db,
            cart_item_id
        )

        if not cart:
            return None

        await CartRepository.delete_cart_item(
            db,
            cart
        )

        return {
            "message": "Item removed successfully"
        }

    @staticmethod
    async def apply_coupon(
        db: AsyncSession,
        payload
    ):
        carts = await CartRepository.get_cart(
            db,
            payload.customer_id
        )

        if not carts:
            return {
                "message": "Cart is empty"
            }

        for item in carts:
            item.coupon_code = payload.coupon_code

        for item in carts:
            await CartRepository.update_cart_item(
                db,
                item
            )

        return {
            "message": "Coupon applied successfully"
        }

    @staticmethod
    async def remove_coupon(
        db: AsyncSession,
        customer_id: UUID
    ):
        return await CartRepository.remove_coupon(
            db,
            customer_id
        )

    @staticmethod
    async def cart_summary(
        db: AsyncSession,
        customer_id: UUID
    ):
        return await CartRepository.cart_summary(
            db,
            customer_id
        )