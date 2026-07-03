from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
 
 
class AudienceSegmentCreate(BaseModel):
    name: str
    description: str | None = None
    segment_type: str
 
 
class AudienceSegmentUpdate(BaseModel):
    name: str
    description: str | None = None
    segment_type: str
    is_active: bool = True
 
 
class AudienceSegmentResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    segment_type: str
    is_active: bool
    created_at: datetime
 
    class Config:
        from_attributes = True
 