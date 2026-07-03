# app/models/upi_account.py
 
import uuid
 
from sqlalchemy import (
    Column,
    String,
    Boolean,
    ForeignKey,
    DateTime
)
 
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
 
from app.config.database import Base
 
 
class UPIAccount(Base):
    __tablename__ = "upi_accounts"
    __table_args__ = {'extend_existing': True}
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    upi_id = Column(String, nullable=False)
 
    bank_name = Column(String)
 
    account_holder_name = Column(String)
 
    is_verified = Column(
        Boolean,
        default=False
    )
 
    is_primary = Column(
        Boolean,
        default=False
    )
 
    status = Column(
        String,
        default="active"
    )
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 