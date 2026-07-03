import uuid
 
from sqlalchemy import (
    Column,
    String,
    Float,
    Boolean,
    DateTime
)
 
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
 
from app.config.database import Base
 
 
class PromoCampaign(Base):
    __tablename__ = "promo_campaigns"
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    campaign_name = Column(
        String(200),
        nullable=False
    )
 
    coupon_code = Column(
        String(50),
        unique=True,
        nullable=False
    )
 
    discount_percentage = Column(
        Float,
        default=0
    )
 
    description = Column(
        String(500),
        nullable=True
    )
 
    is_active = Column(
        Boolean,
        default=True
    )
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 