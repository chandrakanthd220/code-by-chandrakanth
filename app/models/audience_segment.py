import uuid
 
from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
 
from app.config.database import Base
 
 
class AudienceSegment(Base):
    __tablename__ = "audience_segments"
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    name = Column(
        String(100),
        nullable=False,
        unique=True      # prevents duplicate segment names
    )
 
    description = Column(
        String(500),
        nullable=True
    )
 
    segment_type = Column(
        String(50),
        nullable=False
    )
 
    is_active = Column(
        Boolean,
        default=True
    )
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 