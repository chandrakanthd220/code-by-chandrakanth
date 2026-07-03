import uuid
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
from app.config.database import Base


class OrderPreparation(Base):
    __tablename__ = "order_preparations"
    __table_args__ = {'extend_existing': True}

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )

    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)

    current_stage = Column(String, default="ORDER_RECEIVED")
    progress_percent = Column(Integer, default=0)

    estimated_ready_time = Column(DateTime, nullable=True)
    chef_note = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)