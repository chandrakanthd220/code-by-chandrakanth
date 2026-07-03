import uuid
from sqlalchemy import Boolean, Column, String, ForeignKey, Float, DateTime
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from app.config.database import Base

class PayoutAccount(Base):
    __tablename__ = "payout_accounts"
    __table_args__ = {'extend_existing': True}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )

    account_holder_name = Column(String)
    account_number = Column(String)
    ifsc_code = Column(String)
    upi_id = Column(String, nullable=True)

    is_verified = Column(Boolean, default=False)

    amount = Column(Float, default=0)

    reference_id = Column(String, unique=True, nullable=True)

    status = Column(String, default="pending")

    failure_reason = Column(String, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    
    payout_method_id = Column(
    UUID(as_uuid=True),
    ForeignKey("driver_payout_methods.id"),
    nullable=False
    )