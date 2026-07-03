from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
# from httpx import request  # removed: use requests or httpx if needed
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import UUID, select
import os
from uuid import UUID   
import uuid

from sqlalchemy.orm import Session
from app.config.database import get_db
from app.models.delivery import DeliveryAgent, DeliveryRequest, DriverQuickMessage
from app.models.Vehicle import Vehicle
from app.models.PayoutAccount import PayoutAccount
from app.services.delivery_service import BatchService, DeliveryAgentService
from app.services.delivery_service import DeliveryDashboardService
from app.services.delivery_service import DeliveryHomeService
from app.services.delivery_service import RouteService
from app.services.delivery_service import DeliveryService
from app.services.delivery_service import QuickRouteService
from app.schemas.delivery import DriverNavigationResponse
from app.schemas.quick_route import QuickRouteResponse
from app.models.delivery import DriverEarning
from app.models.delivery import DeliveryRequest
from app.services.delivery_service import DeliveryAgentService
from app.services.delivery_service import DriverPayoutService
from app.services.delivery_service import DriverWithdrawalService
from app.schemas.delivery import DriverEarningResponse
from app.schemas.delivery import DriverPayoutResponse
from app.schemas.delivery import WithdrawalRequestSchema
from app.schemas.delivery import WithdrawRequest
from app.models.delivery import DriverPayout
from app.models.delivery import DriverWithdrawal
from app.models.upi_account import UPIAccount
from app.models.settlement import Settlement

router = APIRouter(prefix="/Driver", tags=["Driver"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


async def get_driver_by_delivery_id(db, delivery_agent_id):
    result = await db.execute(
        select(DeliveryAgent).where(DeliveryAgent.id == delivery_agent_id)
    )
    return result.scalar_one_or_none()


@router.post("/upload-license")
async def upload_license(
    delivery_agent_id: uuid.UUID = Form(...),
    license_front: UploadFile = File(None),
    license_back: UploadFile = File(None),
    db: AsyncSession = Depends(get_db)
):
    driver = await get_driver_by_delivery_id(db, delivery_agent_id)

    if not driver:
        raise HTTPException(404, "Driver not found")

    async def save(file):
        if file and file.filename:
            path = f"{UPLOAD_DIR}/{uuid.uuid4()}_{file.filename}"
            with open(path, "wb") as f:
                f.write(await file.read())
            return path
        return None

    driver.license_front_url = await save(license_front)
    driver.license_back_url = await save(license_back)
    driver.is_license_uploaded = True

    await db.commit()
    await db.refresh(driver)

    return {"message": "License uploaded"}


@router.put("/submit-verification/{delivery_agent_id}")
async def submit_verification(delivery_agent_id: uuid.UUID, db: AsyncSession = Depends(get_db)):

    driver = await get_driver_by_delivery_id(db, delivery_agent_id)

    if not driver:
        raise HTTPException(404, "Driver not found")

    if not driver.license_front_url or not driver.license_back_url:
        raise HTTPException(400, "Upload both sides first")

    driver.license_status = "pending"

    await db.commit()

    return {"message": "Submitted for verification"}


@router.post("/vehicle")
async def register_vehicle(
    delivery_agent_id: uuid.UUID = Form(...),
    vehicle_type: str = Form(...),
    registration_number: str = Form(...),
    rc_front: UploadFile = File(None),
    rc_back: UploadFile = File(None),
    insurance: UploadFile = File(None),
    vehicle_photo: UploadFile = File(None),
    db: AsyncSession = Depends(get_db)
):
    driver = await get_driver_by_delivery_id(db, delivery_agent_id)

    if not driver:
        raise HTTPException(404, "Driver not found")

    async def save(file):
        if file and file.filename:
            path = f"{UPLOAD_DIR}/{uuid.uuid4()}_{file.filename}"
            with open(path, "wb") as f:
                f.write(await file.read())
            return path
        return None

    vehicle = Vehicle(
        driver_id=driver.id,
        vehicle_type=vehicle_type,
        registration_number=registration_number,
        rc_front_url=await save(rc_front),
        rc_back_url=await save(rc_back),
        insurance_url=await save(insurance),
        vehicle_photo_url=await save(vehicle_photo),
        status="pending"
    )

    db.add(vehicle)
    await db.commit()
    await db.refresh(vehicle)

    return {"message": "Vehicle uploaded"}


@router.post("/payout")
async def save_payout(
    delivery_agent_id: uuid.UUID = Form(...),
    account_holder_name: str = Form(...),
    account_number: str = Form(...),
    ifsc_code: str = Form(...),
    upi_id: str = Form(None),
    db: AsyncSession = Depends(get_db)
):
    driver = await get_driver_by_delivery_id(db, delivery_agent_id)

    if not driver:
        raise HTTPException(404, "Driver not found")

    payout = PayoutAccount(
        driver_id=driver.id,
        account_holder_name=account_holder_name,
        account_number=account_number,
        ifsc_code=ifsc_code,
        upi_id=upi_id,
        is_verified=False
    )

    db.add(payout)
    await db.commit()

    return {"message": "Payout saved"}


@router.put("/verify-bank/{delivery_agent_id}")
async def verify_bank(delivery_agent_id: uuid.UUID, db: AsyncSession = Depends(get_db)):

    driver = await get_driver_by_delivery_id(db, delivery_agent_id)

    result = await db.execute(
        select(PayoutAccount).where(PayoutAccount.driver_id == driver.id)
    )
    payout = result.scalar_one_or_none()

    if not payout:
        raise HTTPException(404, "Payout not found")

    payout.is_verified = True
    await db.commit()

    return {"message": "Bank verified"}


@router.get("/status/{delivery_agent_id}")
async def get_status(delivery_agent_id: uuid.UUID, db: AsyncSession = Depends(get_db)):

    driver = await get_driver_by_delivery_id(db, delivery_agent_id)

    if not driver:
        raise HTTPException(404, "Driver not found")

    vehicle = (await db.execute(
        select(Vehicle).where(Vehicle.driver_id == driver.id)
    )).scalar_one_or_none()

    payout = (await db.execute(
        select(PayoutAccount).where(PayoutAccount.driver_id == driver.id)
    )).scalar_one_or_none()

    return {
        "license": driver.license_status,
        "vehicle": vehicle.status if vehicle else "pending",
        "bank": "approved" if payout and payout.is_verified else "pending",
        "final_status": get_overall_status(driver, vehicle, payout)
    }

def get_overall_status(driver, vehicle, payout):
    if (
        driver.license_status == "approved"
        and vehicle and vehicle.status == "approved"
        and payout and payout.is_verified
    ):
        return "approved"

    if (
        driver.license_status == "rejected"
        or (vehicle and vehicle.status == "rejected")
    ):
        return "rejected"

    return "in_progress"


@router.get("/dashboard/{delivery_agent_id}")
async def driver_dashboard(
    delivery_agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    dashboard = await DeliveryDashboardService.get_dashboard(
        db,
        delivery_agent_id
    )
 
    if not dashboard:
        raise HTTPException(
            status_code=404,
            detail="Delivery Agent not found"
        )
 
    return dashboard
 
 
@router.get("/home/{delivery_agent_id}")
async def driver_home(
    delivery_agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
 
    result = await DeliveryHomeService.get_home(
        db,
        delivery_agent_id
    )
 
    if not result:
        raise HTTPException(
            status_code=404,
            detail="Delivery Agent not found"
        )
 
    return result
 
 
@router.get("/break/status/{delivery_agent_id}")
async def break_status(
    delivery_agent_id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
):
    return await DeliveryAgentService.break_status(
        session,
        delivery_agent_id
    )
 
@router.put("/availability/{delivery_agent_id}")
async def save_availability_settings(
    delivery_agent_id: uuid.UUID,
 
    is_auto_accept: bool = Form(...),
    working_radius_km: int = Form(...),
 
    accept_cod: bool = Form(...),
    accept_bulk_orders: bool = Form(...),
    accept_fragile_items: bool = Form(...),
    accept_long_distance: bool = Form(...),
 
    vehicle_mode: str = Form(...),
 
    session: AsyncSession = Depends(get_db)
):
 
    return await DeliveryAgentService.save_availability_settings(
        session,
        delivery_agent_id,
        {
            "is_auto_accept": is_auto_accept,
            "working_radius_km": working_radius_km,
            "accept_cod": accept_cod,
            "accept_bulk_orders": accept_bulk_orders,
            "accept_fragile_items": accept_fragile_items,
            "accept_long_distance": accept_long_distance,
            "vehicle_mode": vehicle_mode
        }
    )
 
 
@router.get("/availability/{delivery_agent_id}")
async def get_availability_settings(
    delivery_agent_id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
):
 
 
    return await DeliveryAgentService.get_availability_settings(
        session,
        delivery_agent_id
    )
    
@router.get("/delivery/incoming")
async def incoming_order(
    delivery_agent_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(DeliveryRequest).where(
            DeliveryRequest.delivery_agent_id == delivery_agent_id,
            DeliveryRequest.status == "PENDING",
            DeliveryRequest.expires_at > datetime.utcnow()
        )
    )

    request = result.scalars().first()

    if not request:
        return {
            "message": "No order"
        }

    order_result = await db.execute(
        select(Order).where(
            Order.id == request.order_id
        )
    )

    order = order_result.scalars().first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    remaining_time = int(
        (request.expires_at - datetime.utcnow()).total_seconds()
    )

    return {
        "request_id": str(request.id),
        "timer": remaining_time,
        "earnings": order.delivery_fee,
        "bonus": 2.0 if order.priority == "high" else 0,
        "restaurant_name": order.restaurant_name,
        "pickup_distance": order.pickup_distance,
        "delivery_distance": order.delivery_time,
        "items": order.item_count,
        "is_high_value": order.total > 50
    }

@router.post("/delivery/accept")
async def accept_order(
    request_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(DeliveryRequest).where(
            DeliveryRequest.id == request_id
        )
    )

    request = result.scalars().first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    if request.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="Already handled"
        )

    if request.expires_at < datetime.utcnow():
        request.status = "EXPIRED"

        await db.commit()

        raise HTTPException(
            status_code=400,
            detail="Request expired"
        )

    order_result = await db.execute(
        select(Order).where(
            Order.id == request.order_id
        )
    )

    order = order_result.scalars().first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    request.status = "ACCEPTED"

    order.delivery_agent_id = request.delivery_agent_id
    order.status = OrderStatus.accepted

    await db.commit()

    return {
        "message": "Order accepted"
    }


# ================= REJECT ORDER =================

@router.post("/delivery/reject")
async def reject_order(
    request_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(DeliveryRequest).where(
            DeliveryRequest.id == request_id
        )
    )

    request = result.scalars().first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    request.status = "REJECTED"

    await db.commit()

    
    next_driver_result = await db.execute(
        select(DeliveryAgent).where(
            DeliveryAgent.id != request.delivery_agent_id,
            DeliveryAgent.is_active == True
        )
    )

    next_driver = next_driver_result.scalars().first()

    if next_driver:
        await create_delivery_request(
            request.order_id,
            next_driver.id,
            db
        )

    return {
        "message": "Order rejected and reassigned"
    }

def create_delivery_request(order_id, delivery_agent_id, db: Session):

    request = DeliveryRequest(
        order_id=order_id,
        delivery_agent_id=delivery_agent_id,
        expires_at=datetime.utcnow() + timedelta(seconds=12)
    )

    db.add(request)
    db.commit()
    
@router.get("/delivery/active/{delivery_agent_id}")
async def active_delivery(
    delivery_agent_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(DeliveryRequest).where(
            DeliveryRequest.delivery_agent_id == delivery_agent_id,
            DeliveryRequest.status == "ACCEPTED"
        )
    )

    request = result.scalars().first()

    if not request:
        return {"message": "No active delivery"}

    order_result = await db.execute(
        select(Order).where(Order.id == request.order_id)
    )

    order = order_result.scalars().first()

    if not order:
        raise HTTPException(404, "Order not found")

    return {
        "request_id": str(request.id),
        "order_id": order.id,

        # RESTAURANT (pickup)
        "pickup_name": order.restaurant_name,
        "pickup_address": order.delivery_address,   # FIXED (NOT restaurant_address)

        # EARNINGS
        "earnings": float(order.delivery_fee),
        "bonus": 1.5 if order.priority == "high" else 0,
        "total_earnings": float(order.delivery_fee + (1.5 if order.priority == "high" else 0)),

        # DISTANCE / TIME
        "pickup_distance_km": order.pickup_distance,
        "prep_time": order.prep_time,

        # ORDER INFO
        "items": order.item_count,
        "total": float(order.total),
        "is_high_value": order.total > 50,

        # UI FLAGS
        "status": "ACTIVE_DELIVERY",
        "tag": "Near Restaurant"
    }
    
@router.get("/delivery/navigation/{delivery_agent_id}")
async def delivery_navigation(
    delivery_agent_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    # 1. Get active delivery request
    request_result = await db.execute(
        select(DeliveryRequest).where(
            DeliveryRequest.delivery_agent_id == delivery_agent_id,
            DeliveryRequest.status == "ACCEPTED"
        )
    )

    request = request_result.scalars().first()

    if not request:
        return {"message": "No active delivery"}

    # 2. Get order
    order_result = await db.execute(
        select(Order).where(Order.id == request.order_id)
    )

    order = order_result.scalars().first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # 3. Simulated navigation status (you can replace with Google Maps later)
    distance_km = float(order.pickup_distance or 0)

    # 4. Determine stage
    if distance_km > 1.0:
        status_text = "Heading to Restaurant"
        instruction = "Turn left onto Kingsway"
        eta_text = "in 200m"
        arrived = False
    else:
        status_text = "Arrived at Merchant"
        instruction = "You have arrived"
        eta_text = "Arrived"
        arrived = True

    return {
        "request_id": str(request.id),
        "order_id": order.id,

        # HEADER STATUS
        "status": status_text,
        "eta": eta_text,

        # NAVIGATION
        "instruction": instruction,
        "distance_km": distance_km,
        "destination": order.restaurant_name,

        # LOCATION DATA
        "pickup_address": order.delivery_address,

        # UI FLAGS
        "is_arrived_at_merchant": arrived,

        # SUPPORT
        "support_enabled": True,
        "chat_enabled": True,

        # MAP INFO (future use)
        "route_status": "active",
        "next_step": instruction
    }



@router.get("/driver/state/{delivery_agent_id}")
async def driver_state(
    delivery_agent_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    # check last request (optional)
    result = await db.execute(
        select(DeliveryRequest).where(
            DeliveryRequest.delivery_agent_id == delivery_agent_id
        ).order_by(
            DeliveryRequest.id.desc()
        )
    )

    last_request = result.scalars().first()

    # CASE 1: No request at all
    if not last_request:
        return {
            "state": "IDLE",
            "message": "Waiting for new delivery requests",
            "home_enabled": True,
            "orders_enabled": True,
            "earnings_enabled": True,
            "support_enabled": True
        }

    # CASE 2: Dismissed / rejected
    if last_request.status in ["REJECTED", "EXPIRED", "CANCELLED"]:
        return {
            "state": "DISMISSED",

            "title": "Order Dismissed",
            "message": "We'll find you another request shortly.",

            "last_request_id": str(last_request.id),

            # UI NAVIGATION
            "home": True,
            "orders": True,
            "earnings": True,
            "support": True,

            # cooldown before next request
            "retry_after_seconds": 20
        }

    # CASE 3: fallback (safety)
    return {
        "state": "IDLE",
        "message": "Ready for new requests"
    }
    
@router.post("/delivery/pickup/{order_id}")
async def confirm_pickup(order_id: int, db: AsyncSession = Depends(get_db)):

    result = await db.execute(select(Order).where(Order.id == order_id))
    order = result.scalars().first()

    if not order:
        raise HTTPException(404, "Order not found")

    order.status = OrderStatus.picked_up

    await db.commit()

    return {"message": "Pickup confirmed"}

@router.post("/delivery/proof/submit")
async def submit_proof_of_delivery(
    order_id: int,   
    receiver_name: str = Form(...),
    signature: UploadFile = File(...),
    photo: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):

    # -------------------------
    # 1. GET ORDER
    # -------------------------
    result = await db.execute(
        select(Order).where(Order.id == order_id)
    )

    order = result.scalars().first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # -------------------------
    # 2. SAVE PHOTO
    # -------------------------
    photo_filename = f"{uuid.uuid4()}_{photo.filename}"
    photo_path = os.path.join(UPLOAD_DIR, photo_filename)

    with open(photo_path, "wb") as f:
        f.write(await photo.read())

    # -------------------------
    # 3. SAVE SIGNATURE
    # -------------------------
    signature_filename = f"{uuid.uuid4()}_{signature.filename}"
    signature_path = os.path.join(UPLOAD_DIR, signature_filename)

    with open(signature_path, "wb") as f:
        f.write(await signature.read())

    # -------------------------
    # 4. UPDATE ORDER
    # -------------------------
    order.receiver_name = receiver_name
    order.delivery_photo = photo_path
    order.customer_signature = signature_path
    order.status = OrderStatus.completed
    order.completed_at = datetime.utcnow()

    await db.commit()
    await db.refresh(order)

    # -------------------------
    # 5. RESPONSE
    # -------------------------
    return {
        "message": "Delivery completed successfully",
        "order_id": order.id,
        "status": order.status
    }
    
@router.get(
    "/navigation/{order_id}",
    response_model=DriverNavigationResponse
)
async def get_navigation_screen(
    order_id: int,
    db: AsyncSession = Depends(get_db)
):
    data = await DeliveryService.get_navigation_data(db, order_id)

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return data



@router.get("/driver/routes")
async def get_routes(
    delivery_agent_id: uuid.UUID,
    pickup_lat: float,
    pickup_lng: float,
    drop_lat: float,
    drop_lng: float,
    db: AsyncSession = Depends(get_db)
):
    return await RouteService.get_routes(
        db,
        delivery_agent_id,
        pickup_lat,
        pickup_lng,
        drop_lat,
        drop_lng
    )

@router.post("/driver/start-navigation")
async def start_navigation(
    route_id: str,
    delivery_agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    return {
        "message": "Navigation started",
        "route_id": route_id,
        "navigation_url": f"https://maps.google.com/?q={route_id}"
    }

@router.get("/driver/active-batch")
async def get_active_batch(
    delivery_agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    return await BatchService.get_active_batch(db, delivery_agent_id)


@router.get("/driver/route")
async def get_route(
    delivery_agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    return await RouteService.get_active_route(db, delivery_agent_id)


@router.get(
    "/driver/quick-route/{driver_id}",
    response_model=QuickRouteResponse
)
async def get_quick_route(
    driver_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    return await QuickRouteService.get_quick_route(db, driver_id)





from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,func
import os
from app.schemas.delivery import SOSRequest, SOSLocationRequest, LocationRequest
from fastapi import APIRouter, Depends
from app.config.database import get_db
from datetime import date, timedelta
from typing import Literal
from uuid import UUID
 
from app.config.database import get_db
from app.models.delivery import (
    DriverEarning,
    DriverIncentive,
    DriverIncentiveProgress,
)
from app.schemas.delivery import (
    SOSRequest,
    SOSLocationRequest,
    LocationRequest
)
from app.models.delivery import SecurityAlert
 
 
from app.models.delivery import (
    DriverSOSEvent,
    DriverSecurityAlert,
    EmergencyContact
)
from app.models.order import Order,  OrderStatus
from app.models.restaurant import Restaurant
from app.models.delivery import DriverTripHistory
from app.models.delivery import (
    BonusOpportunity,
    DriverBonus
)
from datetime import datetime,timezone
 
from app.models.delivery import (
    DriverSecurityAlert,
    DriverSecurityStatus,
    DriverSession,
    DeliveryAgent
)
from app.schemas.delivery import AlertConfirmRequest
from app.schemas.delivery import (
    EarningsCreate,
    IncentiveCreate,
    AlertConfirmRequest
)
 
 
@router.post("/earning/add")
async def add_earning(data: EarningsCreate, db: AsyncSession = Depends(get_db)):
    try:
        print("REQUEST RECEIVED:", data)
 
        total = (data.base_fare or 0) + (data.tips or 0) + (data.incentives or 0)
 
        earning = DriverEarning(
            driver_id=data.driver_id,
            earning_date=data.earning_date,
            base_fare=data.base_fare,
            tips=data.tips,
            incentives=data.incentives,
            distance_km=data.distance_km,
            active_minutes=data.active_minutes,
            deliveries=data.deliveries,
            total_earnings=total,
        )
 
        db.add(earning)
 
        print("BEFORE COMMIT")
 
        await db.commit()
 
        print("AFTER COMMIT")
 
        await db.refresh(earning)
 
        return {"message": "Earning Added", "id": str(earning.id)}
 
    except Exception as e:
        await db.rollback()
 
        import traceback
        print("FULL ERROR TRACE:")
        traceback.print_exc()
 
        raise HTTPException(status_code=500, detail=str(e))
 
# =========================
# DAILY EARNINGS
# =========================
@router.get("/earning/{driver_id}")
async def get_daily_earnings(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    today = date.today()
 
    result = await db.execute(
        select(
            func.coalesce(func.sum(DriverEarning.total_earnings), 0),
            func.coalesce(func.sum(DriverEarning.distance_km), 0),
            func.coalesce(func.sum(DriverEarning.active_minutes), 0)
        ).where(
            DriverEarning.driver_id == driver_id,
            DriverEarning.earning_date == today
        )
    )
 
    earnings, distance, minutes = result.one()
 
    return {
        "driver_id": str(driver_id),
        "total_earnings": float(earnings),
        "total_distance": float(distance),
        "active_minutes": int(minutes)
    }
 
# =========================
# STATS
# =========================
@router.get("/stats/{driver_id}")
async def stats(driver_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(
            func.coalesce(func.sum(DriverEarning.total_earnings), 0),
            func.coalesce(func.sum(DriverEarning.distance_km), 0),
        ).where(DriverEarning.driver_id == driver_id)
    )
 
    earnings, distance = result.one()
 
    return {
        "total_earnings": float(earnings or 0),
        "total_distance": float(distance or 0),
    }
 
 
# =========================
# HOURLY EARNINGS
# =========================
 
@router.get("/hourly/{driver_id}")
async def earnings_chart(
    driver_id: UUID,
    period: Literal["today", "week", "month"] = "today",
    db: AsyncSession = Depends(get_db),
):
    today = date.today()
 
    if period == "today":
 
        query = (
            select(
                func.extract(
                    "hour",
                    DriverEarning.created_at
                ).label("hour"),
 
                func.sum(
                    DriverEarning.total_earnings
                ).label("amount")
            )
            .where(
                DriverEarning.driver_id == driver_id,
                DriverEarning.earning_date == today
            )
            .group_by(
                func.extract(
                    "hour",
                    DriverEarning.created_at
                )
            )
            .order_by("hour")
        )
 
        result = await db.execute(query)
 
        return [
            {
                "hour": int(r.hour),
                "amount": float(r.amount)
            }
            for r in result.all()
        ]
 
    elif period == "week":
 
        query = (
            select(
                DriverEarning.earning_date.label("day"),
 
                func.sum(
                    DriverEarning.total_earnings
                ).label("amount")
            )
            .where(
                DriverEarning.driver_id == driver_id,
                DriverEarning.earning_date >= today - timedelta(days=7)
            )
            .group_by(
                DriverEarning.earning_date
            )
            .order_by(
                DriverEarning.earning_date
            )
        )
 
        result = await db.execute(query)
 
        return [
            {
                "day": r.day.strftime("%a"),
                "amount": float(r.amount)
            }
            for r in result.all()
        ]
 
    else:  # month
 
        query = (
            select(
                DriverEarning.earning_date.label("date"),
 
                func.sum(
                    DriverEarning.total_earnings
                ).label("amount")
            )
            .where(
                DriverEarning.driver_id == driver_id,
                DriverEarning.earning_date >= today - timedelta(days=30)
            )
            .group_by(
                DriverEarning.earning_date
            )
            .order_by(
                DriverEarning.earning_date
            )
        )
 
        result = await db.execute(query)
 
        return [
            {
                "date": str(r.date),
                "amount": float(r.amount)
            }
            for r in result.all()
        ]
 
# =========================
# WEEK HELPERS
# =========================
def get_week_range(today: date):
    start = today - timedelta(days=today.weekday())
    end = start + timedelta(days=6)
    return start, end
 
 
# =========================
# WEEKLY SUMMARY
# =========================
@router.get("/weekly-summary/{driver_id}")
async def weekly_summary(driver_id: UUID, db: AsyncSession = Depends(get_db)):
    today = date.today()
    start, end = get_week_range(today)
 
    current = await db.execute(
        select(DriverEarning).where(
            DriverEarning.driver_id == driver_id,
            DriverEarning.earning_date.between(start, end),
        )
    )
    current_rows = current.scalars().all()
 
    last = await db.execute(
        select(DriverEarning).where(
            DriverEarning.driver_id == driver_id,
            DriverEarning.earning_date.between(
                start - timedelta(days=7),
                end - timedelta(days=7),
            ),
        )
    )
    last_rows = last.scalars().all()
 
    def calc(rows):
        return {
            "earnings": sum(
                (r.base_fare or 0) + (r.tips or 0) + (r.incentives or 0)
                for r in rows
            ),
            "distance": sum(r.distance_km or 0 for r in rows),
            "hours": sum(r.active_minutes or 0 for r in rows) / 60,
        }
 
    cur = calc(current_rows)
    lastv = calc(last_rows)
 
    change = 0
    if lastv["earnings"]:
        change = ((cur["earnings"] - lastv["earnings"]) / lastv["earnings"]) * 100
 
    return {
        "total_earnings": cur["earnings"],
        "hours_online": round(cur["hours"], 2),
        "total_distance": cur["distance"],
        "vs_last_week_percent": round(change, 2),
    }
 
 
  
# =========================
# WEEKLY BREAKDOWN
# =========================
@router.get("/weekly-breakdown/{driver_id}")
async def weekly_breakdown(driver_id: UUID, db: AsyncSession = Depends(get_db)):
    today = date.today()
    start, end = get_week_range(today)
 
    result = await db.execute(
        select(DriverEarning).where(
            DriverEarning.driver_id == driver_id,
            DriverEarning.earning_date.between(start, end),
        )
    )
 
    rows = result.scalars().all()
 
    breakdown = {}
 
    for r in rows:
        day = r.earning_date.strftime("%a")
        breakdown[day] = breakdown.get(day, 0) + (
            (r.base_fare or 0) + (r.tips or 0) + (r.incentives or 0)
        )
 
    return breakdown
 
 
# =========================
# EARNINGS DETAILS
# =========================
@router.get("/earnings-details/{driver_id}")
async def earnings_details(driver_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DriverEarning)
        .where(DriverEarning.driver_id == driver_id)
        .order_by(DriverEarning.earning_date.desc())
    )
 
    rows = result.scalars().all()
 
    return [
        {
            "date": r.earning_date,
            "deliveries": r.deliveries,
            "hours": round((r.active_minutes or 0) / 60, 2),
            "earnings": (r.base_fare or 0)
            + (r.tips or 0)
            + (r.incentives or 0),
        }
        for r in rows
    ]
 
 
# =========================
# PERFORMANCE
# =========================
@router.get("/performance/{driver_id}")
async def performance(driver_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DriverEarning).where(DriverEarning.driver_id == driver_id)
    )
 
    rows = result.scalars().all()
 
    total_orders = sum(r.deliveries or 0 for r in rows)
    total_hours = sum(r.active_minutes or 0 for r in rows) / 60
 
    score = (total_orders * 2) + (total_hours * 1.5)
 
    return {"performance_score": round(score, 2)}
 
 
# =========================
# INCENTIVES - CREATE
# =========================
@router.post("/incentive/create")
async def create_incentive(data: IncentiveCreate, db: AsyncSession = Depends(get_db)):
    incentive = DriverIncentive(
        title=data.title,
        description=data.description,
        target_orders=data.target_orders,
        reward_amount=data.reward_amount,
        start_time=data.start_time,
        end_time=data.end_time,
        is_active=True,
    )
 
    db.add(incentive)
    await db.commit()
 
    return {"message": "Incentive Created"}
 
@router.get("/incentives/all")
async def all_incentives(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(DriverIncentive)
        .where(
            DriverIncentive.is_active == True
        )
    )
 
    incentives = result.scalars().all()
 
    return [
        {
            "id": str(i.id),
            "title": i.title,
            "description": i.description,
            "target_orders": i.target_orders,
            "reward_amount": i.reward_amount,
            "start_time": i.start_time,
            "end_time": i.end_time,
        }
        for i in incentives
    ]
 
 
 
@router.get("/incentives/active")
async def active_incentives(
    db: AsyncSession = Depends(get_db)
):
    now = datetime.now(timezone.utc)
 
    result = await db.execute(
        select(DriverIncentive)
        .where(
            DriverIncentive.is_active == True,
            DriverIncentive.start_time <= now,
            DriverIncentive.end_time >= now
        )
    )
 
    incentives = result.scalars().all()
 
    return [
        {
            "id": str(i.id),
            "title": i.title,
            "description": i.description,
            "target_orders": i.target_orders,
            "reward_amount": i.reward_amount,
        }
        for i in incentives
    ]
 
 
 
@router.get("/incentives/expired")
async def expired_incentives(
    db: AsyncSession = Depends(get_db)
):
    now = datetime.now(timezone.utc)
 
    result = await db.execute(
        select(DriverIncentive)
        .where(
            DriverIncentive.end_time < now
        )
    )
 
    incentives = result.scalars().all()
 
    return [
        {
            "id": str(i.id),
            "title": i.title,
            "end_time": i.end_time,
        }
        for i in incentives
    ]
 
@router.get("/incentives/upcoming")
async def upcoming_incentives(
    db: AsyncSession = Depends(get_db)
):
    now = datetime.now(timezone.utc)
 
    result = await db.execute(
        select(DriverIncentive)
        .where(
            DriverIncentive.is_active == True,
            DriverIncentive.start_time > now
        )
        .order_by(
            DriverIncentive.start_time
        )
    )
 
    incentives = result.scalars().all()
 
    return [
        {
            "id": str(i.id),
            "title": i.title,
            "description": i.description,
            "target_orders": i.target_orders,
            "reward_amount": i.reward_amount,
            "start_time": i.start_time,
            "end_time": i.end_time,
        }
        for i in incentives
    ]
 
# =========================
# DASHBOARD
# =========================
@router.get("/incentives/dashboard/{driver_id}")
async def dashboard(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    try:
        result = await db.execute(
            select(
                DriverIncentive,
                DriverIncentiveProgress
            )
            .join(
                DriverIncentiveProgress,
                DriverIncentive.id ==
                DriverIncentiveProgress.incentive_id
            )
            .where(
                DriverIncentiveProgress.driver_id == driver_id,
                DriverIncentive.is_active == True
            )
        )
 
        rows = result.all()
 
        response = []
 
        for incentive, progress in rows:
 
            percentage = (
                progress.completed_orders /
                incentive.target_orders
            ) * 100
 
            response.append({
                "title": incentive.title,
                "description": incentive.description,
                "completed_orders": progress.completed_orders,
                "target_orders": incentive.target_orders,
                "reward": incentive.reward_amount,
                "progress_percentage": round(percentage, 2)
            })
 
        return response
 
    except Exception as e:
        import traceback
        traceback.print_exc()
 
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
   
# =========================
# COMPLETED INCENTIVES
# =========================
@router.get("/incentives/completed/{driver_id}")
async def completed_incentives(driver_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DriverIncentiveProgress, DriverIncentive)
        .join(
            DriverIncentive,
            DriverIncentive.id == DriverIncentiveProgress.incentive_id,
        )
        .where(
            DriverIncentiveProgress.driver_id == driver_id,
            DriverIncentiveProgress.is_completed == True,
        )
    )
 
    rows = result.all()
 
    return [
        {
            "title": incentive.title,
            "reward": progress.reward_earned,
        }
        for progress, incentive in rows
    ]
 
 
@router.get("/history/summary/{driver_id}")
async def history_summary(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(
            func.count(Order.id),
            func.coalesce(func.sum(Order.delivery_fee), 0)
        )
        .where(
            Order.delivery_agent_id == driver_id, 
            Order.status == OrderStatus.completed
        )
    )

    total_trips, total_earnings = result.one()

    return {
        "total_trips": total_trips,
        "total_earnings": total_earnings
    }
    
@router.get("/history/{driver_id}")
async def trip_history(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Order)
        .where(
            Order.delivery_agent_id == driver_id,
            Order.status == OrderStatus.completed
        )
        .order_by(Order.completed_at.desc())
    )
 
    orders = result.scalars().all()
 
    return [
        {
            "order_id": order.id,
            "restaurant_id": str(order.restaurant_id),
            "earnings": order.delivery_fee,
            "total_order_amount": order.total,
            "completed_at": order.completed_at,
            "status": order.status.value
        }
        for order in orders
    ]
 
@router.get("/history/filter/{driver_id}")
async def custom_history(
    driver_id: UUID,
    start_date: date,
    end_date: date,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Order)
        .where(
            Order.delivery_agent_id == driver_id,
            Order.status == OrderStatus.completed,
            func.date(Order.completed_at).between(
                start_date,
                end_date
            )
        )
        .order_by(Order.completed_at.desc())
    )
 
    orders = result.scalars().all()
 
    return [
        {
            "order_id": o.id,
            "earnings": o.delivery_fee,
            "total": o.total,
            "completed_at": o.completed_at
        }
        for o in orders
    ]
    
@router.get("/orders")

async def list_orders(

    db: AsyncSession = Depends(get_db)

):

    result = await db.execute(select(Order))
 
    orders = result.scalars().all()
 
    return [

        {

            "order_id": o.id,

            "status": o.status.value

        }

        for o in orders

    ]
 
 
@router.get("/history/details/{order_id}")
async def order_details(
    order_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Order)
        .where(
            Order.id == order_id
        )
    )
 
    order = result.scalar_one_or_none()
 
    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )
 
    return {
        "order_id": order.id,
        "restaurant_id": str(order.restaurant_id),
        "driver_id": str(order.delivery_agent_id),
        "subtotal": order.subtotal,
        "delivery_fee": order.delivery_fee,
        "total": order.total,
        "status": order.status.value,
        "completed_at": order.completed_at
    }
 
 
@router.get("/summary/{driver_id}")
async def driver_summary(driver_id: str, db: AsyncSession = Depends(get_db)):
 
    today = date.today()
    week_start = today - timedelta(days=7)
 
    # TODAY EARNINGS
    today_query = await db.execute(
        select(func.coalesce(func.sum(DriverEarning.total_earnings), 0))
        .where(
            DriverEarning.driver_id == driver_id,
            DriverEarning.earning_date == today
        )
    )
    today_earnings = today_query.scalar()
 
    # WEEKLY EARNINGS
    week_query = await db.execute(
        select(func.coalesce(func.sum(DriverEarning.total_earnings), 0))
        .where(
            DriverEarning.driver_id == driver_id,
            DriverEarning.earning_date >= week_start
        )
    )
    weekly_earnings = week_query.scalar()
 
    # COMPLETED ORDERS
    order_query = await db.execute(
        select(func.count(DriverTripHistory.id))
        .where(DriverTripHistory.driver_id == driver_id)
    )
    completed_orders = order_query.scalar()
 
    return {
        "today_earnings": today_earnings,
        "weekly_earnings": weekly_earnings,
        "completed_orders": completed_orders
    }

@router.get("/trips/{driver_id}")
async def trip_history(driver_id: str, db: AsyncSession = Depends(get_db)):
 
    result = await db.execute(
        select(DriverTripHistory)
        .where(DriverTripHistory.driver_id == driver_id)
        .order_by(DriverTripHistory.created_at.desc())
    )
 
    trips = result.scalars().all()
 
    return [
        {
            "order_id": t.order_id,
            "restaurant": t.restaurant_name,
            "earnings": t.earnings,
            "distance_km": t.distance_km,
            "status": t.status,
            "completed_at": t.completed_at
        }
        for t in trips
    ]
 
 
@router.get("/opportunities/{driver_id}")
async def bonus_opportunities(driver_id: str, db: AsyncSession = Depends(get_db)):
 
    result = await db.execute(
        select(BonusOpportunity)
        .where(
            BonusOpportunity.driver_id == driver_id,
            BonusOpportunity.active == "true"
        )
    )
 
    opportunities = result.scalars().all()
 
    return [
        {
            "title": o.title,
            "description": o.description,
            "reward_per_order": o.reward_per_order,
            "target_orders": o.target_orders,
            "completed_orders": o.completed_orders
        }
        for o in opportunities
    ]
 
@router.get("/bonus/{driver_id}")
async def bonus_summary(driver_id: str, db: AsyncSession = Depends(get_db)):
 
    result = await db.execute(
        select(func.coalesce(func.sum(DriverBonus.base_bonus), 0))
        .where(DriverBonus.driver_id == driver_id)
    )
 
    bonus_total = result.scalar()
 
    return {
        "total_bonus": bonus_total
    }
 
 
 
@router.get("/bonus/revenue-report/{driver_id}")
async def revenue_report(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    today = date.today()
 
    week_start = today - timedelta(days=7)
 
    result = await db.execute(
        select(
            func.coalesce(
                func.sum(
                    DriverEarning.total_earnings
                ),
                0
            )
        )
        .where(
            DriverEarning.driver_id == driver_id,
            DriverEarning.earning_date >= week_start
        )
    )
 
    weekly_earnings = result.scalar() or 0
 
    order_result = await db.execute(
        select(
            func.count(
                DriverTripHistory.id
            )
        )
        .where(
            DriverTripHistory.driver_id == driver_id
        )
    )
 
    completed_orders = order_result.scalar() or 0
 
    return {
        "weekly_earnings": weekly_earnings,
        "completed_orders": completed_orders,
        "average_per_order":
            round(
                weekly_earnings /
                max(completed_orders, 1),
                2
            )
    }
 
 
@router.get("/security/alerts/{driver_id}")
async def get_security_alerts(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(DriverSecurityAlert)
        .where(
            DriverSecurityAlert.driver_id == driver_id
        )
        .order_by(
            DriverSecurityAlert.created_at.desc()
        )
    )
 
    alerts = result.scalars().all()
 
    return [
        {
            "id": str(alert.id),
            "title": alert.title,
            "description": alert.description,
            "severity": alert.severity,
            "is_read": alert.is_read,
            "created_at": alert.created_at
        }
        for alert in alerts
    ]
from datetime import datetime
import traceback
import uuid
from datetime import datetime
 
@router.post("/security/rescan/{driver_id}")
async def run_security_scan(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    try:
        result = await db.execute(
            select(DriverSecurityStatus)
            .where(
                DriverSecurityStatus.driver_id == driver_id
            )
        )
 
        status = result.scalar_one_or_none()
 
        if not status:
            status = DriverSecurityStatus(
                id=uuid.uuid4(),
                driver_id=driver_id,
                security_status="secure",
                risk_score=0,
                last_scan_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
 
            db.add(status)
 
        else:
            status.last_scan_at = datetime.utcnow()
            status.updated_at = datetime.utcnow()
 
        await db.commit()
        await db.refresh(status)
        return {
            "message": "Security scan completed",
            "security_status": status.security_status,
            "risk_score": status.risk_score
        }
 
    except HTTPException:
        raise
 
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
   

 
@router.post("/security/alerts/confirm/{driver_id}")
async def confirm_login(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    try:
        result = await db.execute(
            select(DriverSecurityAlert)
            .where(
                DriverSecurityAlert.delivery_agent_id == driver_id,  
                DriverSecurityAlert.is_read == False
            )
            .order_by(DriverSecurityAlert.created_at.desc())
            .limit(1)  
        )

        alert = result.scalars().first()

        if not alert:
            raise HTTPException(
                status_code=404,
                detail="No pending alerts"
            )

        alert.is_read = True

        await db.commit()
        await db.refresh(alert)  

        return {
            "message": "Login confirmed",
            "alert_id": str(alert.id)
        }

    except HTTPException:
        raise

    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
        
@router.get("/security/verification-status/{driver_id}")
async def verification_status(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    driver = await db.get(
        DeliveryAgent,
        driver_id
    )
 
    if not driver:
        raise HTTPException(
            status_code=404,
            detail="Driver not found"
        )
 
    return {
        "is_verified": driver.is_verified,
        "verification_status": driver.verification_status
    }
 
 
@router.post("/sos/trigger")
async def trigger_sos(
    payload: SOSRequest,
    db: AsyncSession = Depends(get_db)
):
    sos = DriverSOSEvent(
        driver_id=payload.driver_id,
        latitude=payload.latitude,
        longitude=payload.longitude,
        address=payload.address
    )
 
    db.add(sos)
 
    await db.commit()
 
    await db.refresh(sos)
 
    return {
        "message": "SOS activated",
        "sos_id": str(sos.id)
    }
 
@router.post("/sos/location-update")
async def update_location(
    payload: SOSLocationRequest,
    db: AsyncSession = Depends(get_db)
):
    return {
        "message":"Location updated"
    }
 
 
 
async def notify_security(db: AsyncSession, sos: DriverSOSEvent):
    alert = SecurityAlert(
        sos_id=sos.id,
        driver_id=sos.driver_id,
        message="Driver triggered SOS emergency"
    )
 
    db.add(alert)
    await db.commit()
    await db.refresh(alert)
    return alert
 
async def publish_sos_event(sos_id: UUID):
    # Example: websocket / kafka / redis pubsub
    print(f"📡 SOS broadcast: {sos_id}")
   
from fastapi import HTTPException
from sqlalchemy import select
 
@router.get("/sos/emergency-contacts/{driver_id}")
async def get_contacts(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(EmergencyContact)
        .where(EmergencyContact.driver_id == driver_id)
    )
 
    contacts = result.scalars().all()
 
    if not contacts:
        return {
            "driver_id": str(driver_id),
            "contacts": [],
            "message": "No emergency contacts found"
        }
 
    return {
        "driver_id": str(driver_id),
        "contacts": [
            {
                "id": str(c.id),
                "name": c.name,
                "phone": c.phone,
                "email": c.email,
                "relationship": c.relationship
            }
            for c in contacts
        ]
    }
 
 
@router.post(
    "/sos/resolve/{sos_id}"
)
async def resolve_sos(
    sos_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(DriverSOSEvent)
        .where(
            DriverSOSEvent.id == sos_id
        )
    )
 
    sos = result.scalar_one_or_none()
 
    if not sos:
        raise HTTPException(
            status_code=404,
            detail="SOS not found"
        )
 
    sos.status = "resolved"
 
    sos.resolved_at = datetime.utcnow()
 
    await db.commit()
 
    return {
        "message":"SOS resolved"
    }
 
 
 
from sqlalchemy import select, desc
 
@router.get("/sos/history/{driver_id}")
async def sos_history(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(DriverSOSEvent)
        .where(DriverSOSEvent.driver_id == driver_id)
        .order_by(desc(DriverSOSEvent.triggered_at))
    )
 
    sos_list = result.scalars().all()
 
    if not sos_list:
        return {
            "driver_id": str(driver_id),
            "history": [],
            "message": "No SOS history found"
        }
 
    return {
        "driver_id": str(driver_id),
        "total": len(sos_list),
        "history": [
            {
                "id": str(sos.id),
                "latitude": sos.latitude,
                "longitude": sos.longitude,
                "address": sos.address,
                "status": sos.status,
                "triggered_at": sos.triggered_at,
                "resolved_at": sos.resolved_at
            }
            for sos in sos_list
        ]
    }
 
@router.post("/sos/share-location/{sos_id}")
async def share_location(
    sos_id: UUID,
    payload: LocationRequest,
    db: AsyncSession = Depends(get_db)
):
    # FIXED MODEL NAME
    sos_result = await db.execute(
        select(DriverSOSEvent)
        .where(DriverSOSEvent.id == sos_id)
    )
 
    sos = sos_result.scalar_one_or_none()
 
    if not sos:
        raise HTTPException(
            status_code=404,
            detail="SOS not found"
        )
 
    contacts_result = await db.execute(
        select(EmergencyContact)
        .where(EmergencyContact.driver_id == sos.driver_id)
    )
 
    contacts = contacts_result.scalars().all()
 
    map_link = (
        f"https://maps.google.com/?q="
        f"{payload.latitude},{payload.longitude}"
    )
 
    message = f"""
SOS ALERT
 
Driver triggered emergency alert.
 
Live Location:
{map_link}
"""
 
    for contact in contacts:
 
        await send_sms(
            phone=contact.phone,
            message=message
        )
 
        await send_email(
            email=contact.email,
            subject="Emergency SOS Alert",
            body=message
        )
 
        await send_push_notification(
            user_phone=contact.phone,
            title="SOS Alert",
            body=message
        )
 
    return {
        "message": "Location shared successfully",
        "contacts_notified": len(contacts),
        "location": map_link
    }
 
 
from app.models.delivery import DriverActiveOrder
from app.config.database import get_db
from fastapi import WebSocket, WebSocketDisconnect
 
active_connections = {}
@router.websocket("/ws/location/{driver_id}")
async def driver_location_ws(websocket: WebSocket, driver_id: str):
 
    await websocket.accept()
    active_connections[driver_id] = websocket
 
    async with async_session() as db:
 
        try:
            while True:
                data = await websocket.receive_json()
 
                await update_driver_location(driver_id, data, db)
 
                await broadcast_location(driver_id, data)
 
        except WebSocketDisconnect:
            active_connections.pop(driver_id, None)
 
 
async def update_driver_location(driver_id: str, data: dict, db: AsyncSession):
 
    location = DriverLocation(
        driver_id=driver_id,
        latitude=data["lat"],
        longitude=data["lng"],
        speed=data.get("speed", 0),
        updated_at=datetime.utcnow()
    )
 
    db.add(location)
    await db.commit()
 
from sqlalchemy import select
 
async def get_last_location(driver_id: str, db: AsyncSession):
 
    result = await db.execute(
        select(DriverLocation)
        .where(DriverLocation.driver_id == driver_id)
        .order_by(DriverLocation.updated_at.desc())
    )
 
    return result.scalars().first()
 
 
 
@router.get("/driver/active-order/{driver_id}")
async def get_active_order(driver_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DriverActiveOrder)
        .where(DriverActiveOrder.driver_id == driver_id)
    )
 
    order = result.scalar_one_or_none()
 
    if not order:
        return {"message": "No active order"}
 
    return {
        "order_id": str(order.order_id),
        "customer_name": order.customer_name,
        "address": order.address,
        "status": order.status
    }
 
from sqlalchemy import select
 
async def get_last_location(driver_id: str, db: AsyncSession):
 
    result = await db.execute(
        select(DriverLocation)
        .where(DriverLocation.driver_id == driver_id)
        .order_by(DriverLocation.updated_at.desc())
    )
 
    return result.scalars().first()
 
from math import radians, sin, cos, sqrt, atan2
 
def calculate_eta(lat1, lon1, lat2, lon2):
 
    R = 6371
 
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
 
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
 
    distance = R * c
 
    speed_kmh = 30
    return round((distance / speed_kmh) * 60, 1)
 
async def broadcast_location(driver_id: str, data: dict):
 
    websocket = active_connections.get(driver_id)
 
    if websocket:
        await websocket.send_json({
            "type": "location_update",
            "driver_id": driver_id,
            "data": data
        })
@router.post("/driver/message/send")
async def send_message(
    driver_id: UUID,
    order_id: int,
    message: str,
    db: AsyncSession = Depends(get_db)
):
    try:
        msg = DriverQuickMessage(
            driver_id=driver_id,
            order_id=order_id,
            message=message
        )

        db.add(msg)
        await db.commit()
        await db.refresh(msg)

        # 🔧 disable for now
        # await push_message(order_id, message)

        return {
            "message": "sent",
            "id": msg.id
        }

    except Exception as e:
        await db.rollback()
        raise HTTPException(500, detail=str(e))
@router.post("/driver/call/log")
async def log_call(driver_id: UUID, order_id: int, db: AsyncSession = Depends(get_db)):
    print(f"Anonymous call: driver {driver_id} -> order {order_id}")
    return {"status": "logged"}
 

@router.post("/driver/sos/{driver_id}")
async def trigger_sos(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    try:
        sos = DriverSOSEvent(
            driver_id=driver_id,
            status="active",
            triggered_at=datetime.utcnow()
        )

        db.add(sos)
        await db.commit()
        await db.refresh(sos)  

        # publish AFTER commit + refresh
        await publish_sos_event(str(sos.id))  

        return {
            "message": "SOS triggered",
            "sos_id": str(sos.id)
        }

    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
 
 
@router.get("/issues/categories")
async def get_categories():
    return {
        "categories": [
            {
                "id": 1,
                "key": "restaurant_delay",
                "title": "Restaurant Delay"
            },
            {
                "id": 2,
                "key": "wrong_address",
                "title": "Wrong Address"
            },
            {
                "id": 3,
                "key": "accident_incident",
                "title": "Accident/Incident"
            },
            {
                "id": 4,
                "key": "payment_issue",
                "title": "Payment Issue"
            }
        ]
    }
 
from app.schemas.delivery import IssueReportRequest
from app.models.delivery import (
    DriverIssueReport,
    DriverIssuePhoto
)
 
@router.post("/issues/report")
async def submit_report(
    payload: IssueReportRequest,
    db: AsyncSession = Depends(get_db)
):
    # Verify driver exists
    result = await db.execute(
        select(DeliveryAgent).where(
            DeliveryAgent.id == payload.driver_id
        )
    )
 
    driver = result.scalar_one_or_none()
 
    if not driver:
        raise HTTPException(
            status_code=404,
            detail="Driver not found"
        )
 
    report = DriverIssueReport(
        order_id=payload.order_id,
        driver_id=payload.driver_id,
        category=payload.category,
        description=payload.description
    )
 
    db.add(report)
    await db.commit()
    await db.refresh(report)
 
    return {
        "message": "Issue reported successfully",
        "report_id": report.id
    }
 
 
 
from uuid import UUID
from fastapi import UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import os
 
@router.post("/issues/upload/{report_id}")
async def upload_evidence(
    report_id: UUID,
    file: UploadFile = File(..., description="Upload evidence image"),
    db: AsyncSession = Depends(get_db)
):
    # Create folder if it doesn't exist
    os.makedirs("media/issues", exist_ok=True)
 
    file_path = f"media/issues/{file.filename}"
 
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
 
    photo = DriverIssuePhoto(
        report_id=report_id,
        image_url=file_path
    )
 
    db.add(photo)
    await db.commit()
 
    return {
        "message": "Evidence uploaded successfully",
        "file_name": file.filename,
        "file_path": file_path
    }
 
 
@router.get("/issues/history/{driver_id}")
async def issue_history(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):
 
    result = await db.execute(
        select(DriverIssueReport)
        .where(
            DriverIssueReport.driver_id == driver_id
        )
        .order_by(
            DriverIssueReport.created_at.desc()
        )
    )
 
    reports = result.scalars().all()
 
    return reports
 
from uuid import UUID
from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
 
@router.get("/issues/{report_id}")
async def report_details(
    report_id: UUID,
    db: AsyncSession = Depends(get_db)
):
 
    result = await db.execute(
        select(DriverIssueReport)
        .where(DriverIssueReport.id == report_id)
    )
 
    report = result.scalar_one_or_none()
 
    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )
 
    photos_result = await db.execute(
        select(DriverIssuePhoto)
        .where(
            DriverIssuePhoto.report_id == report_id
        )
    )
 
    photos = photos_result.scalars().all()
 
    return {
        "report_id": str(report.id),
        "order_id": report.order_id,
        "driver_id": str(report.driver_id),
        "category": report.category,
        "description": report.description,
        "status": report.status,
        "created_at": report.created_at,
        "photos": [
            photo.image_url
            for photo in photos
        ]
    }
 
 
@router.patch("/issues/status/{report_id}")
async def update_status(
    report_id: UUID,
    status: str,
    db: AsyncSession = Depends(get_db)
):
 
    result = await db.execute(
        select(DriverIssueReport)
        .where(DriverIssueReport.id == report_id)
    )
 
    report = result.scalar_one_or_none()
 
    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )
 
    valid_status = [
        "open",
        "investigating",
        "resolved",
        "rejected"
    ]
 
    if status not in valid_status:
        raise HTTPException(
            status_code=400,
            detail="Invalid status"
        )
 
    report.status = status
 
    await db.commit()
    await db.refresh(report)
 
    return {
        "message": "Status updated",
        "report_id": str(report.id),
        "status": report.status
    }
    
from sqlalchemy import select, func
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
@router.get("/payout/summary/{driver_id}")
async def payout_summary(
    driver_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    driver = await db.get(DeliveryAgent, driver_id)

    if not driver:
        raise HTTPException(
            status_code=404,
            detail="Driver not found"
        )

    result = await db.execute(
        select(func.sum(PayoutAccount.amount)).where(
            PayoutAccount.driver_id == driver_id,
            PayoutAccount.status == "processed"
        )
    )

    total = result.scalar() or 0

    return {
        "driver_id": str(driver_id),
        "total_withdrawn": float(total),
        "growth_percentage": 12.5,
        "period": "This Month"
    }


# ================= PAYOUT HISTORY =================
@router.get("/payout/history/{driver_id}")
async def payout_history(
    driver_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(PayoutAccount)
        .where(PayoutAccount.driver_id == driver_id)
        .order_by(PayoutAccount.created_at.desc())
    )

    payouts = result.scalars().all()

    return {
        "count": len(payouts),
        "items": [
            {
                "id": str(item.id),
                "amount": float(item.amount or 0),
                "reference_id": item.reference_id,
                "status": item.status,
                "failure_reason": item.failure_reason,
                
                "created_at": item.created_at.isoformat() if item.created_at else None
            }
            for item in payouts
        ]
    }
 
 
# ================= RETRY FAILED PAYOUT =================

@router.put("/retry/{payout_id}")
async def retry_failed_payout(
    payout_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    payout = await db.get(PayoutAccount, payout_id)

    if not payout:
        raise HTTPException(
            status_code=404,
            detail="Payout not found"
        )

    if payout.status != "failed":
        raise HTTPException(
            status_code=400,
            detail=f"Current status is '{payout.status}'"
        )

    payout.status = "pending"
    payout.failure_reason = None

    await db.commit()
    await db.refresh(payout)

    return {
        "message": "Retry initiated successfully",
        "payout_id": str(payout.id),
        "status": payout.status
    }


# ================= PAYOUT RECEIPT =================

@router.get("/receipt/{payout_id}")
async def payout_receipt(
    payout_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    payout = await db.get(PayoutAccount, payout_id)

    if not payout:
        raise HTTPException(
            status_code=404,
            detail="Payout not found"
        )

    return {
        "payout_id": str(payout.id),
        "driver_id": str(payout.driver_id),
        "amount": float(payout.amount or 0),
        "reference_id": payout.reference_id,
        "status": payout.status,
        "failure_reason": payout.failure_reason,
        "created_at": payout.created_at.isoformat()
        if payout.created_at else None
    }

 
# ================= EARNINGS =================
 
@router.get(
    "/earnings/{delivery_agent_id}",
    response_model=DriverEarningResponse
)
async def get_earnings(
    delivery_agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    return await DeliveryAgentService.get_earning_details(
        db,
        delivery_agent_id
    )
 
 
# ================= PAYOUT STATUS =================
 
@router.get(
    "/payout-status/{delivery_agent_id}",
    response_model=DriverPayoutResponse
)
async def get_payout_status(
    delivery_agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    return await DriverPayoutService.get_payout_status(
        db,
        delivery_agent_id
    )
 
 
# ================= WITHDRAW SCREEN =================
@router.get("/withdraw/{driver_id}")
async def get_withdraw_data(
    driver_id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
):
    try:
        return await DriverWithdrawalService.get_withdraw_data(
            session,
            driver_id
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
 
 
# ================= CREATE WITHDRAW =================
 
@router.post("/withdraw")
async def create_withdrawal(
    payload: WithdrawRequest,
    session: AsyncSession = Depends(get_db)
):
    return await DriverWithdrawalService.create_withdrawal(
        session,
        payload.driver_id,
        payload
    )
 
# ================= WITHDRAW HISTORY =================
 
@router.get("/withdraw/history/{driver_id}")
async def withdrawal_history(
    driver_id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
):
    return await DriverWithdrawalService.get_withdrawal_history(
        session,
        driver_id
    )
 
# ================= VERIFY & LINK UPI =================

@router.post("/verify-link")
async def verify_and_link_upi(
    driver_id: UUID = Form(...),
    upi_id: str = Form(...),
    db: AsyncSession = Depends(get_db)
):

    driver = await db.get(DeliveryAgent, driver_id)

    if not driver:
        raise HTTPException(
            status_code=404,
            detail="Delivery Agent not found"
        )

    # remove existing primary
    result = await db.execute(
        select(UPIAccount).where(
            UPIAccount.driver_id == driver_id
        )
    )

    accounts = result.scalars().all()

    for acc in accounts:
        acc.is_primary = False

    account = UPIAccount(
        driver_id=driver_id,
        upi_id=upi_id,
        bank_name="State Bank of India",
        account_holder_name=driver.full_name,
        is_verified=True,
        is_primary=True,
        status="active"
    )

    db.add(account)

    await db.commit()
    await db.refresh(account)

    return {
        "message": "UPI linked successfully",
        "upi_account_id": str(account.id),
        "status": "verified"
    }


# ================= GET LINKED ACCOUNTS =================

@router.get("/accounts/{driver_id}")
async def get_linked_accounts(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(UPIAccount).where(
            UPIAccount.driver_id == driver_id
        )
    )

    accounts = result.scalars().all()

    return {
        "count": len(accounts),
        "accounts": [
            {
                "id": str(acc.id),
                "upi_id": acc.upi_id,
                "bank_name": acc.bank_name,
                "is_primary": acc.is_primary,
                "status": acc.status
            }
            for acc in accounts
        ]
    }


# ================= SET PRIMARY ACCOUNT =================

@router.put("/set-primary/{account_id}")
async def set_primary_account(
    account_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    account = await db.get(UPIAccount, account_id)

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    result = await db.execute(
        select(UPIAccount).where(
            UPIAccount.driver_id == account.driver_id
        )
    )

    accounts = result.scalars().all()

    for item in accounts:
        item.is_primary = False

    account.is_primary = True

    await db.commit()

    return {
        "message": "Primary account updated"
    }


# ================= DELETE ACCOUNT =================

@router.delete("/{account_id}")
async def delete_account(
    account_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    account = await db.get(UPIAccount, account_id)

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    await db.delete(account)

    await db.commit()

    return {
        "message": "Account removed successfully"
    }


# ================= SETTLEMENT STATUS =================

@router.get("/settlement-status/{driver_id}")
async def settlement_status(
    driver_id: UUID,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(UPIAccount).where(
            UPIAccount.driver_id == driver_id,
            UPIAccount.is_primary == True
        )
    )

    primary = result.scalar_one_or_none()

    return {
        "instant_settlement": True,
        "primary_upi": primary.upi_id if primary else None,
        "settlement_time": "Within 5 minutes",
        "policy": (
            "Payments are processed within 5 minutes "
            "of delivery completion."
        )
    }