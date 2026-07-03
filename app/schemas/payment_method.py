from uuid import UUID
from typing import Optional

from pydantic import BaseModel


# -----------------------------
# CARD
# -----------------------------
class CardCreate(BaseModel):
    customer_id: UUID
    provider_name: str
    card_holder_name: str
    card_number: str
    expiry_month: int
    expiry_year: int


# -----------------------------
# UPI
# -----------------------------
class UpiCreate(BaseModel):
    customer_id: UUID
    provider_name: str
    upi_id: str


# -----------------------------
# WALLET
# -----------------------------
class WalletCreate(BaseModel):
    customer_id: UUID
    provider_name: str
    wallet_number: str


# -----------------------------
# CASH ON DELIVERY
# -----------------------------
class CashOnDeliveryCreate(BaseModel):
    customer_id: UUID


# -----------------------------
# UPDATE CARD
# -----------------------------
class CardUpdate(BaseModel):
    provider_name: Optional[str] = None
    card_holder_name: Optional[str] = None
    card_number: Optional[str] = None
    expiry_month: Optional[int] = None
    expiry_year: Optional[int] = None


# -----------------------------
# PAY NOW
# -----------------------------
class PaymentRequest(BaseModel):
    customer_id: UUID
    order_id: UUID
    payment_method_id: UUID
    amount: float


# -----------------------------
# RESPONSE
# -----------------------------
class PaymentMethodResponse(BaseModel):
    id: UUID
    customer_id: UUID
    payment_type: str
    provider_name: str

    upi_id: Optional[str]
    card_holder_name: Optional[str]
    card_number: Optional[str]
    expiry_month: Optional[int]
    expiry_year: Optional[int]
    wallet_number: Optional[str]

    is_default: bool
    is_active: bool

    class Config:
        from_attributes = True