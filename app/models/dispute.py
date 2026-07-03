import uuid
from sqlalchemy import Column, Enum, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.config.database import Base

class DisputeStatus(str, Enum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"
    ESCALATED = "ESCALATED"


class DisputeType(str, Enum):
    ORDER = "ORDER"
    DRIVER = "DRIVER"
    RESTAURANT = "RESTAURANT"
class Dispute(Base):
    __tablename__ = "disputes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    user_id = Column(UUID(as_uuid=True), nullable=True)
    delivery_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )

    dispute_type = Column(String(50))  
    # ORDER / DRIVER / RESTAURANT

    issue = Column(Text, nullable=False)

    status = Column(String(20), default="OPEN")  
    # OPEN / RESOLVED / ESCALATED

    resolution_note = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())