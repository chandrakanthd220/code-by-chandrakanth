import uuid

from sqlalchemy import (
    Column,
    String,
    Boolean,
    Integer,
    ForeignKey
)

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.config.database import Base


class PaymentMethod(Base):
    __tablename__ = "payment_methods"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    customer_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    payment_type = Column(
        String,
        nullable=False
    )

    provider_name = Column(
        String,
        nullable=False
    )

    upi_id = Column(String)

    card_holder_name = Column(String)

    card_number = Column(String)

    expiry_month = Column(Integer)

    expiry_year = Column(Integer)

    wallet_number = Column(String)

    is_default = Column(
        Boolean,
        default=False
    )

    is_active = Column(
        Boolean,
        default=True
    )

    user = relationship("User")