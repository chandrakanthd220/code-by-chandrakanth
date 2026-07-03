from uuid import UUID
from datetime import datetime
 
from pydantic import BaseModel
 
 
class PromoCampaignCreate(BaseModel):
    campaign_name: str
    coupon_code: str
    discount_percentage: float
    description: str | None = None
 
 
class PromoCampaignUpdate(BaseModel):
    campaign_name: str
    coupon_code: str
    discount_percentage: float
    description: str | None = None
    is_active: bool
 
 
class PromoCampaignResponse(BaseModel):
    id: UUID
    campaign_name: str
    coupon_code: str
    discount_percentage: float
    description: str | None
    is_active: bool
    created_at: datetime
 
    class Config:
        from_attributes = True
 