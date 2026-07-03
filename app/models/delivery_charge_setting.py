import uuid
 
from sqlalchemy import Column, Float, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
 
from app.config.database import Base
 
 
class DeliveryChargeSetting(Base):
    __tablename__ = "delivery_charge_settings"
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    base_fee = Column(
        Float,
        nullable=False
    )
 
    per_km_fee = Column(
        Float,
        nullable=False
    )
 
    surge_multiplier = Column(
        Float,
        default=1.0
    )
 
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
 