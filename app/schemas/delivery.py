from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from uuid import UUID


class DeliveryAgentRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(..., max_length=20)

    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    vehicle_type: str = Field(..., max_length=50)
    vehicle_number: str = Field(..., max_length=50)

    driving_license_number: str = Field(..., max_length=100)
    aadhaar_number: str = Field(..., max_length=20)

    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    pincode: str = Field(..., max_length=20)




class DeliveryAgentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: EmailStr
    phone: str
    vehicle_type: str
    vehicle_number: str
    driving_license_number: str
    aadhaar_number: str
    city: str
    state: str
    pincode: str
    status: str
    is_active: bool


class DeliveryAgentRegisterResponse(BaseModel):
    message: str
    delivery_agent_id: UUID
    status: str


class MessageResponse(BaseModel):
    message: str
    
class ShiftResponse(BaseModel):
    id: UUID
    title: str
    start_time: str
    end_time: str
    estimated_earning: float
    is_booked: bool
    demand_tag: str | None
 
 
class DashboardResponse(BaseModel):
    driver_name: str
    online: bool
 
    weekly_hours: float
 
    estimated_earnings: float
 
    shifts: list
 
    challenge: dict
 
    hotspot: dict
class NearbyZoneSchema(BaseModel):
    zone_name: str
    distance_miles: float
    active_orders: int
    earnings_multiplier: float
    demand_level: str
 
    class Config:
        from_attributes = True
 
 
class DeliveryAgentHomeSchema(BaseModel):
    id: str
    name: str
    online: bool
 
 
class DriverHomeResponse(BaseModel):
    delivery_agent: DeliveryAgentHomeSchema
 
    search_placeholder: str
 
    nearby_zones: List[NearbyZoneSchema]
 
    class Config:
        from_attributes = True
 
 
class BreakStartResponse(BaseModel):
    message: str
    break_minutes: int
 
 
class BreakStatusResponse(BaseModel):
    online: bool
    is_on_break: bool
    remaining_minutes: int


class DriverNavigationResponse(BaseModel):
    order_id: int

    restaurant_name: Optional[str] = None
    priority: Optional[str] = None

    distance_km: float
    eta_minutes: int

    next_instruction: Optional[str] = None

    pickup_status: Optional[str] = None

    latitude: Optional[float] = None
    longitude: Optional[float] = None
    



 
from pydantic import BaseModel
from datetime import date, datetime
from uuid import UUID
 
class EarningsCreate(BaseModel):
 
    driver_id: UUID
 
    earning_date: date
 
    base_fare: float
 
    tips: float
 
    incentives: float
 
    distance_km: float
 
    active_minutes: int
    deliveries: int
 
class EarningsResponse(BaseModel):
 
    today_earnings: float
 
    base_fare: float
 
    tips: float
 
    incentives: float
 
    distance_km: float
 
    active_time: str
 
    growth_percentage: float
 
    hourly_earnings: list
 
from datetime import datetime
class IncentiveCreate(BaseModel):
 
    title: str
 
    description: str
 
    target_orders: int
 
    reward_amount: float
    start_time: datetime
    end_time: datetime
 
    is_active: bool = True
 
 
class TripHistoryResponse(BaseModel):
    id: UUID
    order_id: UUID
    restaurant_name: str
    earnings: float
    distance_km: float
    status: str
    completed_at: datetime
 
    class Config:
        from_attributes = True
 
 
class BonusSummaryOut(BaseModel):
    current_bonus: float
    potential_bonus: float
    last_week_change_percent: float
 
    surge_multiplier: float
    loyalty_tier: str
    active_zone: str
 
 
class OpportunityOut(BaseModel):
    type: str
    title: str
    description: str
    reward_per_order: float | None
    target_orders: int | None
    completed_orders: int
    progress_percent: float
 
 
class AlertConfirmRequest(BaseModel):
    alert_id: UUID
 
 
 
 
from pydantic import BaseModel
from uuid import UUID
from typing import Optional
 
 
class SOSRequest(BaseModel):
    driver_id: UUID
    latitude: float
    longitude: float
    address: Optional[str] = None
 
 
class SOSLocationRequest(BaseModel):
    sos_id: UUID
    latitude: float
    longitude: float
 
 
class LocationRequest(BaseModel):
    latitude: float
    longitude: float
 
 
from typing import Optional
from pydantic import BaseModel
from uuid import UUID
 
class IssueReportRequest(BaseModel):
    order_id: Optional[int] = None
    driver_id: UUID
    category: str
    description: str

 
class DriverEarningResponse(BaseModel):
    payout_id: str
    payout_status: str
 
    statement_start: datetime | None = None
    statement_end: datetime | None = None
 
    gross_earnings: Decimal
    platform_fee: Decimal
    service_tax: Decimal
    net_payout: Decimal
 
    pdf_url: str | None = None
   
   
 
class TimelineStep(BaseModel):
    title: str
    status: str
    description: str
    timestamp: datetime | None = None
 
 
class DriverPayoutResponse(BaseModel):
    payout_id: str
    amount: Decimal
 
    estimated_arrival: datetime | None
 
    status: str
 
    transaction_id: str | None
    bank_reference: str | None
 
    timeline: list[TimelineStep]
 
    class Config:
        from_attributes = True
       
class WithdrawalRequestSchema(BaseModel):
    driver_id: UUID
    amount: Decimal
    payout_method: str      
   
   
class WithdrawRequest(BaseModel):
    driver_id: UUID
    payout_method_id: UUID
    amount: float
 
 
class PayoutMethodResponse(BaseModel):
    id: UUID
    method_type: str
    bank_name: str | None = None
    upi_id: str | None = None
    is_default: bool
 
    class Config:
        from_attributes = True
 
 
class WithdrawResponse(BaseModel):
    id: UUID
    amount: Decimal
    status: str
 
    class Config:
        from_attributes = True
class PayoutRequestSchema(BaseModel):
    driver_id: UUID
    payout_method_id: UUID
    amount: float