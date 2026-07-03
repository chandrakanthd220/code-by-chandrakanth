# app/models/push_notification.py
 
import uuid
 
from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
 
from app.config.database import Base
 
 
class PushNotification(Base):
    __tablename__ = "push_notifications"
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    title = Column(String, nullable=False)
 
    message = Column(String, nullable=False)
 
    notification_type = Column(
        String,
        nullable=False
    )
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 