from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    DateTime,
    ForeignKey,
    Boolean,
    Text,
    func,
    Index
)

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum

from enum import Enum
from datetime import datetime, timezone
import uuid

from app.config.database import Base


# ================= ENUMS =================

class OrderStatus(str, Enum):
    pending = "pending"
    accepted = "accepted"
    preparing = "preparing"
    ready = "ready"
    assigned = "assigned"

    picked_up = "picked_up"   
    on_the_way = "on_the_way" 

    packed = "packed"
    completed = "completed"
    cancelled = "cancelled"


class PickupStatus(str, Enum):
    pending = "pending"
    ready = "ready"


class DeliveryInstruction(str, Enum):
    leave_at_door = "leave_at_door"
    signature_required = "signature_required"
from enum import Enum



# ================= ORDER =================

class Order(Base):
    __tablename__ = "orders"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    restaurant_id = Column(
        UUID(as_uuid=True),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    delivery_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=True
    )

    restaurant_name = Column(String, nullable=True)

    priority = Column(String, default="normal")

    # TIMES
    order_time = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    start_time = Column(DateTime(timezone=True))

    completed_at = Column(DateTime(timezone=True))

    # FINANCIALS
    subtotal = Column(Float, default=0)

    delivery_fee = Column(Float, default=0)

    tax_percent = Column(Float, default=8)

    total = Column(Float, default=0)

    # STATUS
    status = Column(
        SQLEnum(
            OrderStatus,
            name="orderstatus",     
            create_type=False
        ),
        default=OrderStatus.pending,
        nullable=False,
        index=True
    )

    pickup_status = Column(
        SQLEnum(
            PickupStatus,
            name="pickupstatus",    
            create_type=False
        ),
        default=PickupStatus.pending,
        nullable=False
    )

    delivery_instruction = Column(
        SQLEnum(
            DeliveryInstruction,
            name="deliveryinstruction",   # IMPORTANT FIX
            create_type=False
        ),
        default=DeliveryInstruction.leave_at_door,
        nullable=False
    )

    # UI FIELDS
    item_count = Column(Integer, default=1)

    pickup_distance = Column(Float, default=0)

    courier_name = Column(String)

    # CUSTOMER
    customer_name = Column(String)

    delivery_address = Column(String)

    # OTHER
    prep_time = Column(Integer, default=0)

    is_urgent = Column(Boolean, default=False)

    special_instructions = Column(String)

    payment_method = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    # RELATIONSHIPS
    user = relationship(
        "User",
        back_populates="orders"
    )

    restaurant = relationship(
        "Restaurant",
        back_populates="orders"
    )

    tracking_updates = relationship(
        "OrderTracking",
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="desc(OrderTracking.created_at)"
    )

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )
    driver = relationship(
    "DeliveryAgent"
    )
 
    courier_rating = Column(String, nullable=True)
    extras = Column(String, nullable=True)
    packaging_notes = Column(String, nullable=True)
    cutlery_required = Column(Boolean, default=True)
    address = Column(Text, nullable=True)
    rating = Column(Float, nullable=True)
    review = Column(Text, nullable=True)
    count = Column(Integer, default=1)
 
    is_repeat = Column(Boolean, default=False)
    preparation_time = Column(Integer, nullable=True)
    delivery_time = Column(Integer, nullable=True)
 
    order_accuracy = Column(Float, default=100)
    customer_satisfaction = Column(Float, default=5.0)
 
    marketing_source = Column(Text, nullable=True)
    campaign_name = Column(Text, nullable=True)
 
    waste_percentage = Column(Float, default=0)
    stock_used = Column(Float, default=0)
 
    staff_rating = Column(Float, default=5.0)
    shift_type = Column(Text, nullable=True)
    
    #delivery_otp = Column(String, nullable=True)
    delivery_photo = Column(String, nullable=True)
    customer_signature = Column(String, nullable=True)
    receiver_name = Column(String, nullable=True)
    delivery_status = Column(String, default="PENDING_DELIVERY")
    # HELPERS
    @property
    def is_completed(self):
        return self.status == OrderStatus.completed

    @property
    def is_cancelled(self):
        return self.status == OrderStatus.cancelled


# ================= ORDER TRACKING =================

class OrderTracking(Base):
    __tablename__ = "order_tracking"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # LOCATION
    latitude = Column(Float, nullable=False)

    longitude = Column(Float, nullable=False)

    # ROUTE DATA
    distance_km = Column(Float, default=0)

    eta_minutes = Column(Integer, default=0)

    # NAVIGATION
    next_instruction = Column(String)

    instruction_distance = Column(Integer)

    # STATUS
    status = Column(
        SQLEnum(
            OrderStatus,
            name="orderstatus",    # IMPORTANT FIX
            create_type=False
        ),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    # RELATIONSHIP
    order = relationship(
        "Order",
        back_populates="tracking_updates"
    )


# INDEX
Index(
    "idx_order_tracking_order_time",
    OrderTracking.order_id,
    OrderTracking.created_at
)