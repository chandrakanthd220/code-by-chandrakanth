from sqlalchemy import Column, Float, Integer, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
 
from app.config.database import Base
 
import uuid
 
 
class RevenueReport(Base):
 
    __tablename__ = "revenue_reports"
    __table_args__ = {'extend_existing': True}
 
    # PRIMARY KEY
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    # FOREIGN KEY
    restaurant_id = Column(
        UUID(as_uuid=True),
        ForeignKey("restaurants.id")
    )
 
    total_revenue = Column(Float, default=0)
 
    total_orders = Column(Integer, default=0)
 
    avg_order_value = Column(Float, default=0)
 
    gst_amount = Column(Float, default=0)
 
    platform_commission = Column(Float, default=0)
 
    delivery_fee = Column(Float, default=0)
 
    net_earnings = Column(Float, default=0)
 
    digital_payments = Column(Float, default=0)
 
    card_payments = Column(Float, default=0)
 
    cash_on_delivery = Column(Float, default=0)
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )