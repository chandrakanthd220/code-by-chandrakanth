from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db

from app.schemas.payment_method import (
    CardCreate,
    CardUpdate,
    UpiCreate,
    WalletCreate,
    CashOnDeliveryCreate,
    PaymentRequest
)

from app.services.payment_method_service import (
    PaymentMethodService
)

router = APIRouter(
    prefix="/customer"
)


@router.get("/payment-methods")
async def get_payment_methods(
    customer_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    return await PaymentMethodService.get_payment_methods(
        db,
        customer_id
    )


@router.post("/payment-methods/cards")
async def add_card(
    payload: CardCreate,
    db: AsyncSession = Depends(get_db)
):
    return await PaymentMethodService.add_card(
        db,
        payload
    )


@router.put("/payment-methods/cards/{card_id}")
async def update_card(
    card_id: UUID,
    payload: CardUpdate,
    db: AsyncSession = Depends(get_db)
):
    card = await PaymentMethodService.update_card(
        db,
        card_id,
        payload
    )

    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    return card


@router.delete("/payment-methods/cards/{card_id}")
async def delete_card(
    card_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    card = await PaymentMethodService.delete_card(
        db,
        card_id
    )

    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    return {
        "message": "Card deleted successfully"
    }


@router.put("/payment-methods/cards/{card_id}/set-default")
async def set_default_card(
    card_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    card = await PaymentMethodService.set_default_card(
        db,
        card_id
    )

    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    return {
        "message": "Default card updated successfully",
        "data": card
    }


@router.post("/payment-methods/upi")
async def add_upi(
    payload: UpiCreate,
    db: AsyncSession = Depends(get_db)
):
    return await PaymentMethodService.add_upi(
        db,
        payload
    )


@router.post("/payment-methods/wallet")
async def add_wallet(
    payload: WalletCreate,
    db: AsyncSession = Depends(get_db)
):
    return await PaymentMethodService.add_wallet(
        db,
        payload
    )


@router.post("/payment-methods/cash-on-delivery")
async def cash_on_delivery(
    payload: CashOnDeliveryCreate,
    db: AsyncSession = Depends(get_db)
):
    return await PaymentMethodService.add_cash_on_delivery(
        db,
        payload
    )


@router.post("/payments/pay-now")
async def pay_now(
    payload: PaymentRequest,
    db: AsyncSession = Depends(get_db)
):
    return await PaymentMethodService.pay_now(
        db,
        payload
    )