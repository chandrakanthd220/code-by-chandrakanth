from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payment_method import PaymentMethod


class PaymentMethodRepository:

    @staticmethod
    async def get_all_payment_methods(
        db: AsyncSession,
        customer_id: UUID
    ):
        result = await db.execute(
            select(PaymentMethod).where(
                PaymentMethod.customer_id == customer_id
            )
        )

        return result.scalars().all()

    @staticmethod
    async def get_payment_method_by_id(
        db: AsyncSession,
        card_id: UUID
    ):
        result = await db.execute(
            select(PaymentMethod).where(
                PaymentMethod.id == card_id
            )
        )

        return result.scalar_one_or_none()

    @staticmethod
    async def create_payment_method(
        db: AsyncSession,
        payment_method: PaymentMethod
    ):
        db.add(payment_method)

        await db.commit()

        await db.refresh(payment_method)

        return payment_method

    @staticmethod
    async def update_payment_method(
        db: AsyncSession,
        payment_method: PaymentMethod
    ):
        await db.commit()

        await db.refresh(payment_method)

        return payment_method

    @staticmethod
    async def delete_payment_method(
        db: AsyncSession,
        payment_method: PaymentMethod
    ):
        await db.delete(payment_method)

        await db.commit()

    @staticmethod
    async def set_default_card(
        db: AsyncSession,
        payment_method: PaymentMethod
    ):
        result = await db.execute(
            select(PaymentMethod).where(
                PaymentMethod.customer_id ==
                payment_method.customer_id
            )
        )

        cards = result.scalars().all()

        for card in cards:
            card.is_default = False

        payment_method.is_default = True

        await db.commit()

        await db.refresh(payment_method)

        return payment_method