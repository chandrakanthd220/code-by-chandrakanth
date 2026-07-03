from sqlalchemy import (
    Column,
    String,
    Boolean,
    Integer,
    DateTime,
    ForeignKey,
    Float
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime
from app.config.database import Base
from sqlalchemy import Numeric
class DeliveryAgent(Base):
    __tablename__ = "delivery_agents"
    __table_args__ = {'extend_existing': True}
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20), nullable=False)
    password_hash = Column(String(255), nullable=False)
 
    vehicle_type = Column(String(50), nullable=False)
    vehicle_number = Column(String(50), nullable=False)
 
    driving_license_number = Column(String(100), nullable=False)
    aadhaar_number = Column(String(20), nullable=False)
 
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    pincode = Column(String(20), nullable=False)
 
    profile_image = Column(String(255))
 
    # --------------------------
    # AVAILABILITY
    # --------------------------
 
    is_active = Column(Boolean, default=False)
 
    is_auto_accept = Column(Boolean, default=False)
 
    working_radius_km = Column(Integer, default=10)
 
    accept_cod = Column(Boolean, default=True)
 
    accept_bulk_orders = Column(Boolean, default=False)
 
    accept_fragile_items = Column(Boolean, default=True)
 
    accept_long_distance = Column(Boolean, default=False)
 
    vehicle_mode = Column(
        String(50),
        default="Electric Scooter"
    )
 
    # --------------------------
    # BREAK MANAGEMENT
    # --------------------------
 
    is_on_break = Column(Boolean, default=False)
 
    today_break_time = Column(
        String,
        default="0m"
    )
 
    goal_completion = Column(
        Integer,
        default=0
    )
 
    deliveries_completed = Column(
        Integer,
        default=0
    )
 
    # --------------------------
    # LICENSE DOCUMENTS
    # --------------------------
 
    license_front_url = Column(String)
 
    license_back_url = Column(String)
 
    is_license_uploaded = Column(
        Boolean,
        default=False
    )
 
    license_status = Column(
        String,
        default="pending"
    )
 
    # --------------------------
    # VERIFICATION
    # --------------------------
 
    verification_status = Column(
        String,
        default="not_submitted"
    )
 
    is_verified = Column(
        Boolean,
        default=False
    )
 
    status = Column(
        String(20),
        default="pending"
    )
 
    approved_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True
    )
 
    approved_at = Column(
        DateTime(timezone=True),
        nullable=True
    )
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
 
# =====================================================
# DRIVER DASHBOARD STATS
# =====================================================
 
 
class DriverStats(Base):
    __tablename__ = "driver_stats"
    __table_args__ = {'extend_existing': True}
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    delivery_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    # Earnings
    today_earnings = Column(Float, default=0)
    estimated_earnings = Column(Float, default=0)
 
    # Goals
    daily_goal = Column(Float, default=200)
    weekly_hours = Column(Float, default=0)
 
    # Orders
    completed_orders = Column(Integer, default=0)
    total_orders = Column(Integer, default=0)
 
    # Performance
    rating = Column(Float, default=5.0)
    acceptance_rate = Column(Float, default=100)
 
    # Audit
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 
# =====================================================
# ACTIVE ORDER
# =====================================================
 
class DriverOrder(Base):
    __tablename__ = "driver_orders"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    delivery_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    restaurant_name = Column(String)
 
    drop_distance = Column(Float)
 
    status = Column(
        String,
        default="assigned"
    )
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 
 
# =====================================================
# SHIFT
# =====================================================
 
 
 
 
class DriverShift(Base):
    __tablename__ = "driver_shifts"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    delivery_agent_id = Column(UUID(as_uuid=True),ForeignKey("delivery_agents.id"),nullable=False)
    title = Column(String,nullable=False)
    start_time = Column(String,nullable=False)
    end_time = Column(String,nullable=False)
    estimated_earning = Column(Float,default=0)
    is_booked = Column(Boolean,default=False)
    demand_tag = Column(String,nullable=True)
    status = Column(String,default="upcoming")
 
# =====================================================
# PEAK HOUR BONUS
# =====================================================
 
class PeakHourBonus(Base):
    __tablename__ = "peak_hour_bonus"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    bonus_amount = Column(Float, default=2.50)
 
    active = Column(Boolean, default=True)
 
    expires_in_minutes = Column(Integer, default=42)
 
 
# =====================================================
# EARNING BOOST
# =====================================================
 
class EarningsBoost(Base):
    __tablename__ = "earnings_boost"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    zone_name = Column(String)
 
    boost_percentage = Column(Integer)
 
    active = Column(Boolean, default=True)
 
 
 
class DriverChallenge(Base):
    __tablename__ = "driver_challenges"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
 
    delivery_agent_id = Column(UUID(as_uuid=True),ForeignKey("delivery_agents.id"),nullable=False)
 
    title = Column(String)
    description = Column(String)
 
    reward_amount = Column(Float)
 
 
class DriverHotspot(Base):
    __tablename__ = "driver_hotspots"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    zone_name = Column(String)
 
    bonus_amount = Column(Float)
 
 
# Break Management
is_on_break = Column(Boolean, default=False)
break_minutes = Column(Integer, default=15)
 
 
 
 


 
import uuid
 
from sqlalchemy import (
    Column,
    String,
    Float,
    Integer,
    Date,
    DateTime,
    ForeignKey
)
 
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
 
from app.config.database import Base
 
 
class DriverEarning(Base):
    __tablename__ = "driver_earnings"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    earning_date = Column(Date, nullable=False)
 
    base_fare = Column(Float, default=0)
    tips = Column(Float, default=0)
    incentives = Column(Float, default=0)
 
    distance_km = Column(Float, default=0)
    active_minutes = Column(Integer, default=0)
 
    deliveries = Column(Integer, default=0)
 
    total_earnings = Column(Float, default=0)   # <-- ADD THIS
    
    payout_id = Column(String(100), unique=True)
 
    statement_start = Column(DateTime(timezone=True))
    statement_end = Column(DateTime(timezone=True))
 
    gross_earnings = Column(
        Numeric(10, 2),
        default=0
    )
 
    platform_fee = Column(
        Numeric(10, 2),
        default=0
    )
 
    service_tax = Column(
        Numeric(10, 2),
        default=0
    )
 
    net_payout = Column(
        Numeric(10, 2),
        default=0
    )
 
    payout_status = Column(
        String(20),
        default="processing"
    )
 
    pdf_url = Column(String)
 
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    
 
class DriverIncentive(Base):
    __tablename__ = "driver_incentives"
    __table_args__ = {'extend_existing': True}
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    title = Column(String, nullable=False)
 
    description = Column(String)
 
    target_orders = Column(Integer)
 
    reward_amount = Column(Float)
 
    start_time = Column(DateTime(timezone=True))
 
    end_time = Column(DateTime(timezone=True))
 
    is_active = Column(Boolean, default=True)
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 
 
 
class DriverIncentiveProgress(Base):
    __tablename__ = "driver_incentive_progress"
    __table_args__ = {'extend_existing': True}
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    incentive_id = Column(
        UUID(as_uuid=True),
        ForeignKey("driver_incentives.id"),
        nullable=False
    )
 
    completed_orders = Column(Integer, default=0)
 
    reward_earned = Column(Float, default=0)
 
    is_completed = Column(Boolean, default=False)
 
 
 
 
class DriverTripHistory(Base):
    __tablename__ = "driver_trip_history"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    # order_id = Column(
    #     Integer,
    #     ForeignKey("orders.id"),
    #     nullable=False
    # )
    order_id = Column(Integer, nullable=False)
 
    restaurant_name = Column(String, nullable=False)
 
    earnings = Column(Float, default=0)
 
    distance_km = Column(Float, default=0)
 
    status = Column(String, default="completed")
 
    completed_at = Column(DateTime(timezone=True))
 
    created_at = Column(DateTime(timezone=True), server_default=func.now())
 
 
 
 
 
 
class DriverBonus(Base):
    __tablename__ = "driver_bonuses"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    driver_id = Column(UUID(as_uuid=True), ForeignKey("delivery_agents.id"))
 
    earning_date = Column(Date)
 
    base_bonus = Column(Float, default=0)
    tips = Column(Float, default=0)
    incentives = Column(Float, default=0)
 
    surge_multiplier = Column(Float, default=1.0)
    loyalty_tier = Column(String, default="Bronze")
 
    active_zone = Column(String, default="Unknown")
 
 
class BonusOpportunity(Base):
    __tablename__ = "bonus_opportunities"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    driver_id = Column(UUID(as_uuid=True), ForeignKey("delivery_agents.id"))
 
    type = Column(String)  
    title = Column(String)
    description = Column(String)
 
    reward_per_order = Column(Float, nullable=True)
    target_orders = Column(Integer, nullable=True)
    completed_orders = Column(Integer, default=0)
 
    active = Column(String, default="true")
 
import uuid
 
class DriverSecurityStatus(Base):
    __tablename__ = "driver_security_status"
    __table_args__ = {'extend_existing': True}
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    security_status = Column(String, default="secure")
 
    risk_score = Column(Integer, default=0)
 
    last_scan_at = Column(DateTime(timezone=True))
 
    updated_at = Column(DateTime(timezone=True))
   
class DriverSecurityAlert(Base):
    __tablename__ = "driver_security_alerts"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True)
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id")
    )
 
    alert_type = Column(String)
 
    title = Column(String)
 
    description = Column(String)
 
    severity = Column(String)
 
    is_read = Column(Boolean, default=False)
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 
class DriverSession(Base):
    __tablename__ = "driver_sessions"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True)
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id")
    )
 
    device_name = Column(String)
 
    ip_address = Column(String)
 
    is_active = Column(Boolean, default=True)
 
    last_seen = Column(
        DateTime(timezone=True)
    )
 
 
 
class DriverEmergencyContact(Base):
    __tablename__ = "driver_emergency_contacts"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    name = Column(String, nullable=False)
 
    relationship = Column(String)
 
    phone_number = Column(String, nullable=False)
 
    is_primary = Column(Boolean, default=False)
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()  
    )
 
class DriverSOSEvent(Base):
    __tablename__ = "driver_sos_events"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    latitude = Column(Float)
 
    longitude = Column(Float)
 
    address = Column(String)
 
    status = Column(
        String,
        default="active"
    )
 
    triggered_at = Column(
        DateTime(timezone=True),
        server_default=func.now()  
    )
 
    resolved_at = Column(
        DateTime(timezone=True)
    )
 
class SecurityAlert(Base):
    __tablename__ = "security_alerts"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    sos_id = Column(
        UUID(as_uuid=True),
        ForeignKey("driver_sos_events.id")
    )
 
    message = Column(String)
 
    is_acknowledged = Column(
        Boolean,
        default=False
    )
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()  
    )
 
class EmergencyContact(Base):
    __tablename__ = "emergency_contacts"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id")
    )
 
    name = Column(String)
 
    phone = Column(String)
 
    email = Column(String)
 
    relationship = Column(String)
 
 
 
class DriverActiveOrder(Base):
    __tablename__ = "driver_active_orders"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    driver_id = Column(UUID, index=True)
    order_id = Column(UUID, index=True)
 
    customer_name = Column(String)
    address = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
 
    status = Column(String, default="in_progress")
    created_at = Column(DateTime, default=datetime.utcnow)
 
class DriverLocation(Base):
    __tablename__ = "driver_locations"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    driver_id = Column(UUID, index=True)
 
    latitude = Column(Float)
    longitude = Column(Float)
 
    speed = Column(Float, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow)
 
class DriverQuickMessage(Base):
    __tablename__ = "driver_quick_messages"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    driver_id = Column(UUID)
 
    message = Column(String)
    order_id = Column(Integer, nullable=True)
    sent_at = Column(DateTime, default=datetime.utcnow)
 
 
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
 
class DriverIssueReport(Base):
    __tablename__ = "driver_issue_reports"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    order_id = Column(Integer, nullable=True)
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    category = Column(String, nullable=False)
 
    description = Column(Text)
 
    status = Column(String, default="open")
 
    created_at = Column(DateTime, default=datetime.utcnow)
 
 
class DriverIssuePhoto(Base):
    __tablename__ = "driver_issue_photos"
    __table_args__ = {'extend_existing': True}
 
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
 
    report_id = Column(
        UUID(as_uuid=True),
        ForeignKey("driver_issue_reports.id"),
        nullable=False
    )
 
    image_url = Column(String, nullable=False)
 
    uploaded_at = Column(DateTime, default=datetime.utcnow)
from sqlalchemy import Numeric
 

class DriverPayout(Base):
    __tablename__ = "driver_payouts"
    __table_args__ = {'extend_existing': True}
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    payout_id = Column(String(50), unique=True)
 
    amount = Column(Numeric(10, 2))
 
    estimated_arrival = Column(DateTime(timezone=True))
 
    status = Column(
        String(30),
        default="processing"
    )
 
    transaction_id = Column(String(100))
 
    bank_reference = Column(String(100))
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
   
class DriverWithdrawal(Base):
    __tablename__ = "driver_withdrawals"
    __table_args__ = {'extend_existing': True}
 
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
 
    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )
 
    payout_method_id = Column(
        UUID(as_uuid=True),
        ForeignKey("driver_payout_methods.id"),
        nullable=False
    )
 
    amount = Column(
        Numeric(10, 2),
        nullable=False
    )
 
    status = Column(
        String(30),
        default="processing"
    )
 
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
   
class DriverPayoutMethod(Base):
    __tablename__ = "driver_payout_methods"
    __table_args__ = {'extend_existing': True}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    driver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )

    method_type = Column(String(20), nullable=False)  # BANK / UPI
    
    account_holder_name = Column(String(100))
    bank_name = Column(String(100))
    account_number = Column(String(50))
    ifsc_code = Column(String(20))

    upi_id = Column(String(100))

    is_default = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        onupdate=func.now()
    )

class DeliveryRequest(Base):
    __tablename__ = "delivery_requests"
    __table_args__ = {'extend_existing': True}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )

    delivery_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("delivery_agents.id"),
        nullable=False
    )

    status = Column(
        String,
        default="PENDING"
    )  

    expires_at = Column(DateTime, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )