from celery import result
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select
from uuid import UUID  
from app.api.v1 import restaurant
from app.models import restaurant
from app.config.security import hash_password
from app.repositories.delivery_repository import DeliveryAgentRepository
from app.utils.email_utils import send_delivery_approved_email, send_delivery_rejected_email
from app.models.order import Order, OrderStatus
from app.models.order import OrderTracking
from app.models.PayoutAccount import PayoutAccount
from datetime import datetime, timedelta
import uuid
from app.models.delivery import (
    DeliveryAgent,
    DriverEarning,
    DriverStats,
    DriverOrder,
    DriverShift,
    PeakHourBonus,
    EarningsBoost,
    DriverChallenge,
    DriverHotspot
)
from app.models.delivery import (
    DriverEarning,
    DriverWithdrawal,
    DriverPayoutMethod
)
 
from app.models.delivery import DriverEarning
from app.models.delivery import DriverPayout
from app.models.delivery import DeliveryAgent

class DeliveryAgentService:
    @staticmethod
    async def register(session: AsyncSession, payload: dict):
        if payload["password"] != payload["confirm_password"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password and confirm password do not match",
            )

        existing = await DeliveryAgentRepository.get_by_email(session, payload["email"])
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Delivery agent already registered",
            )

        data = payload.copy()
        data.pop("confirm_password")
        data["password_hash"] = hash_password(data.pop("password"))
        data["status"] = "pending"
        data["is_active"] = False

        delivery_agent = await DeliveryAgentRepository.create_delivery_agent(session, data)
        return delivery_agent

    @staticmethod
    async def pending_list(session: AsyncSession):
        return await DeliveryAgentRepository.list_pending(session)

    @staticmethod
    async def approve_delivery_agent(session, delivery_agent_id, approved_by):
        delivery_agent = await DeliveryAgentRepository.get_by_id(
            session, delivery_agent_id
        )

        if not delivery_agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Delivery agent not found",
            )

        if delivery_agent.status == "approved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Delivery agent already approved",
            )

        approved_delivery_agent = await DeliveryAgentRepository.approve(
            session, delivery_agent, approved_by
        )

        try:
            send_delivery_approved_email(
                to_email=approved_delivery_agent.email,
                full_name=approved_delivery_agent.full_name,
            )
        except Exception:
            pass

        return approved_delivery_agent

    @staticmethod
    async def reject_delivery_agent(session, delivery_agent_id, approved_by):
        delivery_agent = await DeliveryAgentRepository.get_by_id(
            session, delivery_agent_id
        )

        if not delivery_agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Delivery agent not found",
            )

        if delivery_agent.status == "rejected":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Delivery agent already rejected",
            )

        rejected_delivery_agent = await DeliveryAgentRepository.reject(
            session, delivery_agent, approved_by
        )

        try:
            send_delivery_rejected_email(
                to_email=rejected_delivery_agent.email,
                full_name=rejected_delivery_agent.full_name,
            )
        except Exception:
            pass

        return rejected_delivery_agent
    
    @staticmethod
    async def get_all_delivery_agents(session):
        return await DeliveryAgentRepository.get_all(session)

    @staticmethod
    async def get_delivery_agent_by_id(session, delivery_agent_id):
        delivery_agent = await DeliveryAgentRepository.get_by_id(
            session,
            delivery_agent_id,
        )

        if not delivery_agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Delivery agent not found",
            )

        return delivery_agent
    
    @staticmethod
    async def get_earning_details(
        session,
        driver_id
    ):
        result = await session.execute(
            select(DriverEarning)
            .where(
                DriverEarning.driver_id == driver_id
            )
            .order_by(
                DriverEarning.created_at.desc()
            )
        )
 
        earning = result.scalar_one_or_none()
 
        if not earning:
            return {
                "payout_id": "",
                "payout_status": "no_earnings",
                "statement_start": None,
                "statement_end": None,
                "gross_earnings": 0.0,
                "platform_fee": 0.0,
                "service_tax": 0.0,
                "net_payout": 0.0,
                "pdf_url": None
            }
 
        return {
            "payout_id": earning.payout_id,
            "payout_status": earning.payout_status,
            "statement_start": earning.statement_start,
            "statement_end": earning.statement_end,
            "gross_earnings": earning.gross_earnings,
            "platform_fee": earning.platform_fee,
            "service_tax": earning.service_tax,
            "net_payout": earning.net_payout,
            "pdf_url": earning.pdf_url
        }
 
 
    # ==========================
    # BREAK MANAGEMENT
    # ==========================
 
    @staticmethod
    async def start_break(
        session,
        delivery_agent_id
    ):
 
        agent = await session.get(
            DeliveryAgent,
            delivery_agent_id
        )
 
        if not agent:
            raise HTTPException(
                status_code=404,
                detail="Delivery agent not found"
            )
 
        agent.is_on_break = True
 
        await session.commit()
 
        return {
            "message": "Break started",
            "break_minutes": 15
        }
 
    @staticmethod
    async def end_break(
        session,
        delivery_agent_id
    ):
 
        agent = await session.get(
            DeliveryAgent,
            delivery_agent_id
        )
 
        if not agent:
            raise HTTPException(
                status_code=404,
                detail="Delivery agent not found"
            )
 
        agent.is_on_break = False
 
        await session.commit()
 
        return {
            "message": "Break ended"
        }
 
    @staticmethod
    async def break_status(
        session,
        delivery_agent_id
    ):
 
        agent = await session.get(
            DeliveryAgent,
            delivery_agent_id
        )
 
        if not agent:
            raise HTTPException(
                status_code=404,
                detail="Delivery agent not found"
            )
 
        return {
    "online": agent.is_active,
    "is_on_break": agent.is_on_break,
    "remaining_minutes": 12 if agent.is_on_break else 0,
    "today_break_time": agent.today_break_time,
    "goal_completion": agent.goal_completion,
    "deliveries_completed": agent.deliveries_completed
}
 
    # ==========================
    # AVAILABILITY SETTINGS
    # ==========================
 
    @staticmethod
    async def save_availability_settings(
        session,
        delivery_agent_id,
        payload
    ):
 
        agent = await session.get(
            DeliveryAgent,
            delivery_agent_id
        )
 
        if not agent:
            raise HTTPException(
                status_code=404,
                detail="Delivery agent not found"
            )
 
        agent.is_auto_accept = payload["is_auto_accept"]
        agent.working_radius_km = payload["working_radius_km"]
 
        agent.accept_cod = payload["accept_cod"]
        agent.accept_bulk_orders = payload["accept_bulk_orders"]
        agent.accept_fragile_items = payload["accept_fragile_items"]
        agent.accept_long_distance = payload["accept_long_distance"]
 
        agent.vehicle_mode = payload["vehicle_mode"]
 
        await session.commit()
 
        return {
            "message": "Availability settings updated successfully"
        }
 
    @staticmethod
    async def get_availability_settings(
        session,
        delivery_agent_id
    ):
 
        agent = await session.get(
            DeliveryAgent,
            delivery_agent_id
        )
 
        if not agent:
            raise HTTPException(
                status_code=404,
                detail="Delivery agent not found"
            )
 
        return {
            "online": agent.is_active,
            "auto_accept_orders": agent.is_auto_accept,
            "working_radius_km": agent.working_radius_km,
            "cash_on_delivery": agent.accept_cod,
            "bulk_orders": agent.accept_bulk_orders,
            "fragile_items": agent.accept_fragile_items,
            "long_distance_trips": agent.accept_long_distance,
            "vehicle_mode": agent.vehicle_mode
        }
 
 
class DeliveryDashboardService:
  
   @staticmethod
   async def get_dashboard(
    db: AsyncSession,
    delivery_agent_id: uuid.UUID
):

    agent = await db.get(DeliveryAgent, delivery_agent_id)

    if not agent:
        return {"error": "Delivery agent not found"}

    # Stats
    stats = (await db.execute(
        select(DriverStats).where(
            DriverStats.delivery_agent_id == delivery_agent_id
        )
    )).scalar_one_or_none()

    # Active Order (IMPORTANT FIX: filter assigned)
    active_order = (await db.execute(
        select(DriverOrder).where(
            DriverOrder.delivery_agent_id == delivery_agent_id,
            DriverOrder.status == "assigned"
        )
    )).scalar_one_or_none()

    # Peak
    peak = (await db.execute(
        select(PeakHourBonus).where(PeakHourBonus.active.is_(True))
    )).scalar_one_or_none()

    # Boost
    boost = (await db.execute(
        select(EarningsBoost).where(EarningsBoost.active.is_(True))
    )).scalar_one_or_none()

    return {
        #  NAVIGATION (FOR YOUR SCREEN TOP)
        "navigation": {
            "instruction": "Turn left onto Kingsway",
            "distance_to_turn": 200,
            "voice_enabled": True
        },

        # CURRENT ORDER (BOTTOM CARD UI)
        "current_order": {
            "order_id": str(active_order.id) if active_order else None,
            "restaurant_name": active_order.restaurant_name if active_order else None,
            "distance": active_order.drop_distance if active_order else None,
            "eta_minutes": 4,
            "priority": True if active_order else False,
            "status": active_order.status if active_order else None
        },

        #  DRIVER INFO
        "driver": {
            "id": str(agent.id),
            "name": agent.full_name,
            "is_active": agent.is_active,
            "is_on_break": agent.is_on_break
        },

        #  STATS (optional UI)
        "stats": {
            "today_earnings": stats.today_earnings if stats else 0,
            "completed_orders": stats.completed_orders if stats else 0,
            "rating": stats.rating if stats else 5.0
        },

        #  BONUS
        "bonus": {
            "amount": peak.bonus_amount if peak else 0,
            "expires_in_minutes": peak.expires_in_minutes if peak else 0
        },

        #  BOOST
        "boost": {
            "percentage": boost.boost_percentage if boost else 0,
            "zone": boost.zone_name if boost else None
        }
    }
 
 
 
class DeliveryHomeService:
 
    @staticmethod
    async def get_home(
        db,
        delivery_agent_id
    ):
 
        # Delivery Agent from DB
        agent = await db.get(
            DeliveryAgent,
            delivery_agent_id
        )
 
        if not agent:
            return None
 
        # Hotspots from DB
        hotspot_result = await db.execute(
            select(DriverHotspot)
        )
 
        hotspots = hotspot_result.scalars().all()
 
        return {
 
            "delivery_agent": {
                "id": str(agent.id),
                "name": agent.full_name,
                "online": agent.is_active
            },
 
            "nearby_zones": [
                {
                    "id": str(hotspot.id),
                    "zone_name": hotspot.zone_name,
                    "distance_miles": hotspot.distance_miles,
                    "active_orders": hotspot.active_orders,
                    "earnings_multiplier": hotspot.earnings_multiplier,
                    "demand_level": hotspot.demand_level
                }
                for hotspot in hotspots
            ]
        }
class RouteService:

    #  MULTIPLE ROUTES (MAP SCREEN)
    @staticmethod
    async def get_routes(
        db: AsyncSession,
        delivery_agent_id,
        pickup_lat: float,
        pickup_lng: float,
        drop_lat: float,
        drop_lng: float
    ):
        agent = await db.get(DeliveryAgent, delivery_agent_id)
        if not agent:
            return {"error": "Delivery agent not found"}

        return {
            "traffic": {
                "status": "Moderate",
                "message": "Clean Routes Available"
            },
            "routes": [
                {
                    "route_id": "route_a",
                    "label": "Route A (Fastest)",
                    "tag": "OPTIMAL",
                    "path": "Via Highway 101",
                    "distance_miles": 8.4,
                    "eta_minutes": 12,
                    "avoid_tolls": False
                },
                {
                    "route_id": "route_b",
                    "label": "Route B (Avoids tolls)",
                    "tag": None,
                    "path": "Via Bay View St",
                    "distance_miles": 10.2,
                    "eta_minutes": 18,
                    "avoid_tolls": True
                }
            ],
            "default_selected": "route_a"
        }

    # DRIVER ROUTE DASHBOARD (YOUR UI SCREEN)
    @staticmethod
    async def get_active_route(db: AsyncSession, delivery_agent_id):

        agent = await db.get(DeliveryAgent, delivery_agent_id)

        if not agent:
            return {"error": "Driver not found"}

        result = await db.execute(
            select(Order).where(
                Order.delivery_agent_id == delivery_agent_id,
                Order.status.in_([
                    OrderStatus.assigned.value,
                    OrderStatus.picked.value
                ])
            ).order_by(Order.id.desc())
        )

        order = result.scalars().first()

        if not order:
            return {"message": "No active route"}

        now = datetime.utcnow()

        remaining_minutes = order.delivery_time or 10

        eta_time = now + timedelta(minutes=remaining_minutes)

        early_by = 4 if remaining_minutes > 5 else 0

        total_time = (order.prep_time or 5) + (order.delivery_time or 10)

        elapsed = 5

        progress = int((elapsed / total_time) * 100)

        pickup_done = order.status in [
            OrderStatus.picked.value,
            OrderStatus.completed.value
        ]

        return {
            "estimated_delivery_time": eta_time.strftime("%I:%M %p"),

            "arriving_early": early_by,

            "progress": progress,

            "timeline": {
                "merchant_pickup": {
                    "completed": pickup_done,

                    "time": (
                        order.start_time.strftime("%I:%M %p")
                        if order.start_time else None
                    ),

                    "duration": order.prep_time or 3
                },

                "driving": {
                    "active": order.status == OrderStatus.picked.value,

                    "remaining_time": remaining_minutes,

                    "remaining_distance": order.pickup_distance
                },

                "delivery": {
                    "eta": eta_time.strftime("%I:%M %p")
                }
            },

            "traffic_note": (
                "Clear route ahead. "
                "Estimated time reduced by 2 minutes."
            )
        }
class BatchService:

    @staticmethod
    async def get_active_batch(db: AsyncSession, delivery_agent_id):

        # Validate driver
        agent = await db.get(DeliveryAgent, delivery_agent_id)
        if not agent:
            return {"error": "Delivery agent not found"}

        #  Get active orders (this is your "batch")
        result = await db.execute(
            select(Order).where(
                Order.delivery_agent_id == delivery_agent_id,
                Order.status.in_(["assigned", "picked"])
            )
        )
        orders = result.scalars().all()

        if not orders:
            return {"message": "No active deliveries"}

        pickups = []
        dropoffs = []

        for idx, order in enumerate(orders, start=1):

            #  PICKUP
            pickups.append({
                "id": f"P{idx}",
                "restaurant_name": order.restaurant_name,
                "order_id": str(order.id),
                "items": order.item_count,
                "distance_miles": order.pickup_distance,
                "expected_ready_minutes": order.prep_time,
                "status": order.pickup_status  # ready / pending
            })

            # DROPOFF
            dropoffs.append({
                "id": f"D{idx}",
                "customer_name": order.customer_name,
                "address": order.delivery_address,
                "instruction": order.delivery_instruction
            })

        return {
            "batch": {
                "batch_id": f"B-{delivery_agent_id.hex[:4]}",
                "status": "in_progress",
                "stops_remaining": len(orders)
            },
            "pickups": pickups,
            "dropoffs": dropoffs
        }
class DeliveryService:

    @staticmethod
    async def get_navigation_data(db, order_id: int):

        result = await db.execute(
            select(Order, OrderTracking)
            .outerjoin(OrderTracking, Order.id == OrderTracking.order_id)
            .where(Order.id == order_id)
        )

        row = result.first()

        if not row:
            return None

        order, tracking = row

        return {
            "order_id": order.id,
            "restaurant_name": order.restaurant_name,
            "priority": order.priority,

            "distance_km": tracking.distance_km if tracking else 0,
            "eta_minutes": tracking.eta_minutes if tracking else 0,

            "next_instruction": tracking.next_instruction if tracking else None,

            "pickup_status": order.pickup_status,

            "latitude": tracking.latitude if tracking else None,
            "longitude": tracking.longitude if tracking else None,
        }
class QuickRouteService:

    @staticmethod
    async def get_quick_route(db: AsyncSession, driver_id):

        result = await db.execute(
            select(Order).where(
                Order.delivery_agent_id == driver_id,
                Order.status.in_([
                    OrderStatus.assigned,
                    OrderStatus.picked,
                    OrderStatus.ready
                ])
            )
        )

        orders = result.scalars().all()

        # EMPTY STATE
        if not orders:
            return {
                "distance_saved_km": 0,
                "time_saved_min": 0,
                "stops": [],
                "route_label": "A",
                "status": "no_active_orders"
            }

        stops = []

        # Warehouse (start point)
        stops.append({
            "id": 1,
            "name": "Warehouse A",
            "type": "warehouse",
            "time": "08:45 AM"
        })

        total_distance = 0
        naive_distance = 0

        # Orders -> pickup + drop
        for o in orders:

            # Pickup
            stops.append({
                "id": o.id,
                "name": o.restaurant_name or "Restaurant",
                "type": "pickup",
                "time": "08:45 AM"
            })

            # Drop
            stops.append({
                "id": o.id,
                "name": o.customer_name or "Customer",
                "type": "drop",
                "time": "09:12 AM"
            })

            # fake routing calc (replace later with Google Maps / OSRM)
            total_distance += 2.0
            naive_distance += 2.8

        distance_saved = round(naive_distance - total_distance, 2)
        time_saved = int(distance_saved * 2.5)

        return {
            "distance_saved_km": distance_saved,
            "time_saved_min": time_saved,
            "stops": stops,
            "route_label": "A",
            "status": "active"
        }

    @staticmethod
    async def get_optimized_route(db: AsyncSession, driver_id: uuid.UUID):

        driver_uuid = UUID(driver_id)   

        result = await db.execute(
            select(Order)
            .where(Order.delivery_agent_id == driver_uuid)
            .where(
                Order.status.in_([
                    OrderStatus.assigned.value,
                    OrderStatus.picked.value,
                    OrderStatus.ready.value
                ])
            )
        )

        orders = result.scalars().all()

        if not orders:
            return {
                "driver_id": driver_id,
                "status": "Active",
                "distance_saved_km": 0,
                "time_saved_min": 0,
                "stops": [],
                "current_lat": None,
                "current_lng": None,
                "route_polyline": None
            }

        stops = []

        stops.append({
            "id": 0,
            "name": "Warehouse A",
            "type": "warehouse",
            "time": "08:45 AM"
        })

        total_distance = 0
        naive_distance = 0

        for o in orders:

            stops.append({
                "id": o.id,
                "name": o.restaurant_name or "Restaurant",
                "type": "pickup",
                "time": None
            })

            stops.append({
                "id": o.id,
                "name": o.customer_name or "Customer",
                "type": "drop",
                "time": None
            })

            total_distance += 3.2
            naive_distance += 4.5

        distance_saved = round(naive_distance - total_distance, 2)
        time_saved = int(distance_saved * 2.5)

        return {
            "driver_id": driver_id,
            "status": "Active",

            "distance_saved_km": distance_saved,
            "time_saved_min": time_saved,

            "stops": stops,

            "current_lat": 12.9716,
            "current_lng": 77.5946,

            "route_polyline": None
        }

 
class DriverPayoutService:
 
    @staticmethod
    async def get_payout_status(
        session,
        driver_id
    ):
        result = await session.execute(
            select(DriverPayout)
            .where(DriverPayout.driver_id == driver_id)
            .order_by(DriverPayout.created_at.desc())
        )
 
        payout = result.scalar_one_or_none()
 
        if not payout:
            return {
                "payout_id": "",
                "amount": 0.0,
                "estimated_arrival": None,
                "status": "no_payout",
                "transaction_id": None,
                "bank_reference": None,
                "timeline": []
            }
 
        timeline = [
            {
                "title": "Request Received",
                "status": "completed",
                "description": "Withdrawal request received",
                "timestamp": payout.created_at
            },
            {
                "title": "Processing by Bank",
                "status": "in_progress",
                "description": "Bank verification in progress",
                "timestamp": None
            },
            {
                "title": "Transfer Successful",
                "status": "pending",
                "description": "Waiting for completion",
                "timestamp": None
            }
        ]
 
        return {
            "payout_id": payout.payout_id,
            "amount": payout.amount,
            "estimated_arrival": payout.estimated_arrival,
            "status": payout.status,
            "transaction_id": payout.transaction_id,
            "bank_reference": payout.bank_reference,
            "timeline": timeline
        }
       
class DriverWithdrawalService:

    @staticmethod
    async def get_withdraw_data(session, driver_id):

        # ================= TOTAL EARNINGS =================
        earnings_result = await session.execute(
            select(func.sum(DriverEarning.net_payout))
            .where(DriverEarning.driver_id == driver_id)
        )

        total_earnings = earnings_result.scalar() or 0

        # ================= WITHDRAWN AMOUNT =================
        withdrawal_result = await session.execute(
            select(func.sum(DriverWithdrawal.amount))
            .where(DriverWithdrawal.driver_id == driver_id)
        )

        withdrawn_amount = withdrawal_result.scalar() or 0

        available_balance = float(total_earnings) - float(withdrawn_amount)

        # ================= PAYOUT METHOD =================
        payout_result = await session.execute(
            select(DriverPayoutMethod)
            .where(DriverPayoutMethod.driver_id == driver_id)
        )

        payout_method = payout_result.scalars().first()

        return {
            "available_balance": available_balance,
            "instant_payout": True,
            "bank_name": payout_method.bank_name if payout_method else "",
            "account_last4": (
                payout_method.account_number[-4:]
                if payout_method and payout_method.account_number
                else ""
            ),
            "upi_id": payout_method.upi_id if payout_method else "",
            "estimated_arrival": "5-10 minutes"
        }

    # ================= CREATE WITHDRAWAL =================
    @staticmethod
    async def create_withdrawal(session, driver_id, payload):

        try:
            #  validate payout method FIRST
            payout_method = await session.get(
                DriverPayoutMethod,
                payload.payout_method_id
            )

            if not payout_method:
                raise HTTPException(
                    status_code=404,
                    detail="Invalid payout method"
                )

            # create withdrawal safely
            withdrawal = PayoutAccount(
                driver_id=driver_id,
                payout_method_id=payout_method.id,
                amount=payload.amount,
                status="processing"
            )

            session.add(withdrawal)

            await session.commit()
            await session.refresh(withdrawal)

            return {
                "withdrawal_id": str(withdrawal.id),
                "amount": float(withdrawal.amount),
                "status": withdrawal.status
            }

        except Exception as e:
            await session.rollback()
            raise HTTPException(
                status_code=500,
                detail=str(e)
            )

    # ================= WITHDRAW HISTORY =================
    @staticmethod
    async def get_withdrawal_history(session, driver_id):

        result = await session.execute(
            select(DriverWithdrawal)
            .where(DriverWithdrawal.driver_id == driver_id)
            .order_by(DriverWithdrawal.created_at.desc())
        )

        withdrawals = result.scalars().all()

        return [
            {
                "withdrawal_id": str(item.id),
                "amount": float(item.amount),
                "status": item.status,
                "created_at": item.created_at
            }
            for item in withdrawals
        ]