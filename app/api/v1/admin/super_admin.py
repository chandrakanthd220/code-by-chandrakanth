from sqlalchemy import select
from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.core.dependencies import require_super_admin
from app.models.user import User
from app.models.dispute import Dispute
from app.models.PayoutAccount import PayoutAccount

from app.schemas.delivery import DeliveryAgentOut
from app.schemas.restaurant import (
    RestaurantApprovalResponse,
    RestaurantOut,
    PendingRestaurantsResponse,
)

from app.schemas.dashboard import (
    BusinessKPIDashboardResponse,
    LiveOrdersDashboardResponse,
)

from app.schemas.analysis import (
    RevenueAnalyticsResponse,
    SalesAnalyticsResponse,
    AudienceAnalyticsResponse,
    HeatmapResponse,
    AnalyticsDashboardResponse,
)

from app.schemas.customer import (
    CustomerResponse,
    CustomerBlockRequest,
    MessageResponse,
)

from app.schemas.order import (
    ResolveDisputeRequest,
    EscalateDisputeRequest,
)

from app.schemas.payment import (
    ApprovePayoutRequest,
    RejectPayoutRequest,
)

from app.schemas.delivery_charge import DeliveryChargeCreate
from app.schemas.push_notification import PushNotificationCreate
from app.schemas.audience_segment import (
    AudienceSegmentCreate,
    AudienceSegmentUpdate,
    AudienceSegmentResponse
)
from app.schemas.promo_campaign import (
    PromoCampaignCreate,
    PromoCampaignUpdate,
    PromoCampaignResponse
)

from app.services.delivery_service import DeliveryAgentService
from app.services.restaurant_service import RestaurantService
from app.services.dashboard_service import DashboardService
from app.services.analysis_service import AnalyticsService
from app.services.customer_service import CustomerService
from app.services.delivery_charge_service import DeliveryChargeService
from app.services.push_notification_service import PushNotificationService
from app.services.audience_segment_service import AudienceSegmentService
from app.services.promo_campaign_service import PromoCampaignService

router = APIRouter(
    prefix="/Super_admin",
    tags=["Super Admin"]
)

# =====================================================
# RESTAURANTS
# =====================================================

@router.get("/pending", response_model=PendingRestaurantsResponse, dependencies=[Depends(require_super_admin)])
async def pending_restaurants(session: AsyncSession = Depends(get_db)):
    return await RestaurantService.get_pending_restaurants(session)


@router.post("/{restaurant_id}/approve", dependencies=[Depends(require_super_admin)])
async def approve_restaurant(restaurant_id: UUID, session: AsyncSession = Depends(get_db)):
    await RestaurantService.approve_restaurant(session, restaurant_id)
    return {"message": "Restaurant approved successfully"}


@router.post("/{restaurant_id}/reject", dependencies=[Depends(require_super_admin)])
async def reject_restaurant(restaurant_id: UUID, session: AsyncSession = Depends(get_db)):
    await RestaurantService.reject_restaurant(session, restaurant_id)
    return {"message": "Restaurant rejected successfully"}


# =====================================================
# DELIVERY AGENTS
# =====================================================

@router.get("/pending-delivery", response_model=list[DeliveryAgentOut], dependencies=[Depends(require_super_admin)])
async def pending_delivery_agents(session: AsyncSession = Depends(get_db)):
    return await DeliveryAgentService.pending_list(session)


@router.post("/{delivery_agent_id}/approve-delivery", dependencies=[Depends(require_super_admin)])
async def approve_delivery_agent(delivery_agent_id: UUID, session: AsyncSession = Depends(get_db)):
    await DeliveryAgentService.approve_delivery_agent(session, delivery_agent_id)
    return {"message": "Delivery agent approved successfully"}


@router.post("/{delivery_agent_id}/reject-delivery", dependencies=[Depends(require_super_admin)])
async def reject_delivery_agent(delivery_agent_id: UUID, session: AsyncSession = Depends(get_db)):
    await DeliveryAgentService.reject_delivery_agent(session, delivery_agent_id)
    return {"message": "Delivery agent rejected successfully"}


@router.get("/customers", response_model=list[CustomerResponse])
async def get_customers(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await CustomerService.get_customers(db)


@router.get("/customers/{user_id}", response_model=CustomerResponse)
async def get_customer(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await CustomerService.get_customer(user_id, db)


@router.post("/customers/block")
async def block_customer(
    request: CustomerBlockRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await CustomerService.block_customer(request.user_id, db)


# =====================================================
# DASHBOARD (YOUR ADDED CODE)
# =====================================================

@router.get("/dashboard/operations")
async def get_operations_dashboard(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await DashboardService.get_operations_dashboard(db)


@router.get(
    "/dashboard/business-kpi",
    response_model=BusinessKPIDashboardResponse
)
async def get_business_kpi_dashboard(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await DashboardService.get_business_kpi_dashboard(db)


@router.get(
    "/dashboard/live-orders",
    response_model=LiveOrdersDashboardResponse
)
async def get_live_orders_dashboard(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await DashboardService.get_live_orders_dashboard(db)


# =====================================================
# ANALYTICS (YOUR ADDED CODE)
# =====================================================

@router.get("/revenue", response_model=RevenueAnalyticsResponse)
async def revenue(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await AnalyticsService.revenue(db)


@router.get("/sales", response_model=SalesAnalyticsResponse)
async def sales(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await AnalyticsService.sales(db)


@router.get("/audience", response_model=AudienceAnalyticsResponse)
async def audience(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await AnalyticsService.audience(db)


@router.get("/heatmap", response_model=HeatmapResponse)
async def heatmap(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await AnalyticsService.heatmap(db)


@router.get("/dashboard", response_model=AnalyticsDashboardResponse)
async def dashboard(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await AnalyticsService.dashboard(db)


# =====================================================
# DISPUTES (ADMIN ONLY FIXED)
# =====================================================

@router.get("/disputes")
async def get_disputes(
    status: Optional[str] = Query(None),
    dispute_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    query = select(Dispute)

    if status:
        query = query.where(Dispute.status == status)

    if dispute_type:
        query = query.where(Dispute.dispute_type == dispute_type)

    result = await db.execute(query.order_by(Dispute.created_at.desc()))
    disputes = result.scalars().all()

    return [
        {
            "id": str(d.id),
            "type": d.dispute_type,
            "status": d.status,
            "issue": d.issue,
            "order_id": str(d.order_id) if d.order_id else None,
            "created_at": d.created_at,
        }
        for d in disputes
    ]


@router.post("/disputes/resolve")
async def resolve_dispute(
    payload: ResolveDisputeRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    result = await db.execute(
        select(Dispute).where(Dispute.id == payload.dispute_id)
    )
    dispute = result.scalar_one_or_none()

    if not dispute:
        raise HTTPException(404, "Dispute not found")

    if dispute.status == "RESOLVED":
        raise HTTPException(400, "Already resolved")

    dispute.status = "RESOLVED"
    dispute.resolution_note = payload.resolution_note

    await db.commit()
    return {"message": "Dispute resolved"}


@router.post("/disputes/escalate")
async def escalate_dispute(
    payload: EscalateDisputeRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    result = await db.execute(
        select(Dispute).where(Dispute.id == payload.dispute_id)
    )
    dispute = result.scalar_one_or_none()

    if not dispute:
        raise HTTPException(404, "Dispute not found")

    if dispute.status == "RESOLVED":
        raise HTTPException(400, "Cannot escalate resolved dispute")

    dispute.status = "ESCALATED"
    dispute.resolution_note = payload.note

    await db.commit()
    return {"message": "Dispute escalated"}


# =====================================================
# PAYOUTS (ADMIN ONLY FIXED)
# =====================================================

@router.get("/payouts/pending")
async def get_pending_payouts(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    result = await db.execute(
        select(PayoutAccount).where(PayoutAccount.status == "pending")
    )

    payouts = result.scalars().all()

    return {
        "count": len(payouts),
        "items": [
            {
                "id": str(p.id),
                "driver_id": str(p.driver_id),
                "amount": p.amount,
                "account_holder_name": p.account_holder_name,
                "account_number": p.account_number,
                "ifsc_code": p.ifsc_code,
                "upi_id": p.upi_id,
                "status": p.status,
                "created_at": p.created_at
            }
            for p in payouts
        ]
    }


@router.post("/payouts/approve")
async def approve_payout(
    payload: ApprovePayoutRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    result = await db.execute(
        select(PayoutAccount).where(PayoutAccount.id == payload.payout_id)
    )
    payout = result.scalar_one_or_none()

    if not payout:
        raise HTTPException(404, "Payout not found")

    if payout.status != "pending":
        raise HTTPException(400, "Already processed")

    payout.status = "processed"
    payout.reference_id = payload.reference_id

    await db.commit()
    return {"message": "Payout approved"}


@router.post("/payouts/reject")
async def reject_payout(
    payload: RejectPayoutRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    result = await db.execute(
        select(PayoutAccount).where(PayoutAccount.id == payload.payout_id)
    )
    payout = result.scalar_one_or_none()

    if not payout:
        raise HTTPException(404, "Payout not found")

    if payout.status != "pending":
        raise HTTPException(400, "Already processed")

    payout.status = "failed"
    payout.failure_reason = payload.reason

    await db.commit()
    return {"message": "Payout rejected"}


# =====================================================
# DELIVERY CHARGE + NOTIFICATIONS + CAMPAIGNS
# =====================================================

@router.post("/delivery-charge")
async def save_delivery_charge(
    payload: DeliveryChargeCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await DeliveryChargeService.save_settings(db, payload)


@router.get("/delivery-charge")
async def get_delivery_charge(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await DeliveryChargeService.get_settings(db)


@router.post("/send")
async def send_notification(
    payload: PushNotificationCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await PushNotificationService.send_notification(db, payload)


# =====================================================
# AUDIENCE SEGMENTS
# =====================================================

@router.post("/audience-segments", response_model=AudienceSegmentResponse)
async def create_segment(
    payload: AudienceSegmentCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await AudienceSegmentService.create_segment(db, payload)


@router.get("/audience-segments", response_model=list[AudienceSegmentResponse])
async def get_segments(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await AudienceSegmentService.get_segments(db)


@router.put("/audience-segments/{segment_id}", response_model=AudienceSegmentResponse)
async def update_segment(
    segment_id: UUID,
    payload: AudienceSegmentUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await AudienceSegmentService.update_segment(db, segment_id, payload)


# =====================================================
# PROMO CAMPAIGNS (FIXED + CLEAN)
# =====================================================

@router.post("/promo-campaigns", response_model=PromoCampaignResponse)
async def create_campaign(
    payload: PromoCampaignCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await PromoCampaignService.create_campaign(db, payload)


@router.get("/promo-campaigns")
async def get_campaigns(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await PromoCampaignService.get_campaigns(db)


@router.put("/promo-campaigns/{campaign_id}", response_model=PromoCampaignResponse)
async def update_campaign(
    campaign_id: UUID,
    payload: PromoCampaignUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_super_admin)
):
    return await PromoCampaignService.update_campaign(db, campaign_id, payload)