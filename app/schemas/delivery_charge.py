from pydantic import BaseModel
 
 
class DeliveryChargeCreate(BaseModel):
    base_fee: float
    per_km_fee: float
    surge_multiplier: float = 1.0
 
 
class DeliveryChargeResponse(BaseModel):
    base_fee: float
    per_km_fee: float
    surge_multiplier: float
 
    class Config:
        from_attributes = True
 