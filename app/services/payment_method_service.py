from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payment_method import PaymentMethod

from app.repositories.payment_repository import PaymentMethodRepository
class PaymentMethodService:

    @staticmethod
    async def get_payment_methods(
        db: AsyncSession,
        customer_id: UUID
    ):
        return await PaymentMethodRepository.get_all_payment_methods(
            db,
            customer_id
        )

    @staticmethod
    async def add_card(
        db: AsyncSession,
        payload
    ):
        payment_method = PaymentMethod(
            customer_id=payload.customer_id,
            payment_type="CARD",
            provider_name=payload.provider_name,
            card_holder_name=payload.card_holder_name,
            card_number=payload.card_number,
            expiry_month=payload.expiry_month,
            expiry_year=payload.expiry_year
        )

        return await PaymentMethodRepository.create_payment_method(
            db,
            payment_method
        )

    @staticmethod
    async def add_upi(
        db: AsyncSession,
        payload
    ):
        payment_method = PaymentMethod(
            customer_id=payload.customer_id,
            payment_type="UPI",
            provider_name=payload.provider_name,
            upi_id=payload.upi_id
        )

        return await PaymentMethodRepository.create_payment_method(
            db,
            payment_method
        )

    @staticmethod
    async def add_wallet(
        db: AsyncSession,
        payload
    ):
        payment_method = PaymentMethod(
            customer_id=payload.customer_id,
            payment_type="WALLET",
            provider_name=payload.provider_name,
            wallet_number=payload.wallet_number
        )

        return await PaymentMethodRepository.create_payment_method(
            db,
            payment_method
        )

    @staticmethod
    async def add_cash_on_delivery(
        db: AsyncSession,
        payload
    ):
        payment_method = PaymentMethod(
            customer_id=payload.customer_id,
            payment_type="CASH_ON_DELIVERY",
            provider_name="Cash on Delivery"
        )

        return await PaymentMethodRepository.create_payment_method(
            db,
            payment_method
        )

    @staticmethod
    async def update_card(
        db: AsyncSession,
        card_id: UUID,
        payload
    ):
        payment_method = (
            await PaymentMethodRepository.get_payment_method_by_id(
                db,
                card_id
            )
        )

        if not payment_method:
            return None

        payment_method.provider_name = payload.provider_name
        payment_method.card_holder_name = payload.card_holder_name
        payment_method.card_number = payload.card_number
        payment_method.expiry_month = payload.expiry_month
        payment_method.expiry_year = payload.expiry_year

        return await PaymentMethodRepository.update_payment_method(
            db,
            payment_method
        )

    @staticmethod
    async def delete_card(
        db: AsyncSession,
        card_id: UUID
    ):
        payment_method = (
            await PaymentMethodRepository.get_payment_method_by_id(
                db,
                card_id
            )
        )

        if not payment_method:
            return None

        await PaymentMethodRepository.delete_payment_method(
            db,
            payment_method
        )

        return {
            "message": "Card deleted successfully"
        }

    @staticmethod
    async def set_default_card(
        db: AsyncSession,
        card_id: UUID
    ):
        payment_method = (
            await PaymentMethodRepository.get_payment_method_by_id(
                db,
                card_id
            )
        )

        if not payment_method:
            return None

        return await PaymentMethodRepository.set_default_card(
            db,
            payment_method
        )
