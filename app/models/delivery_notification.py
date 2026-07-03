import uuid

from sqlalchemy import Column, String, Text, Boolean, DateTime, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.config.database import Base


class DeliveryNotification(Base):

    __tablename__ = "delivery_notifications"
    __table_args__ = {"extend_existing": True}

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    order_id = Column(Integer, nullable=False)

    user_id = Column(UUID(as_uuid=True), nullable=True)

    title = Column(String(255), nullable=False)

    message = Column(Text, nullable=True)

    notification_type = Column(
        String(100),
        nullable=True,
        default="delivery"
    )

    is_read = Column(Boolean, default=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )