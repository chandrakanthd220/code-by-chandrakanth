from sqlalchemy import select, func

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order
from app.models.order import OrderTracking
from app.models.user import User
from app.models.order import OrderStatus

from app.schemas.analysis import (
    RevenueAnalyticsResponse,
    SalesAnalyticsResponse,
    AudienceAnalyticsResponse,
    AudienceSegment,
    HeatmapResponse,
    HeatmapPoint,
    AnalyticsDashboardResponse,
)


class AnalyticsService:

    # ---------------------------------------------------
    # Revenue Analytics
    # ---------------------------------------------------

    @staticmethod
    async def revenue(db: AsyncSession):

        total_revenue = await db.scalar(
            select(func.coalesce(func.sum(Order.total), 0))
        )

        avg_order = await db.scalar(
            select(func.coalesce(func.avg(Order.total), 0))
        )

        return RevenueAnalyticsResponse(
            total_revenue=float(total_revenue),
            average_order_value=float(avg_order),
        )

    # ---------------------------------------------------
    # Sales Analytics
    # ---------------------------------------------------

    @staticmethod
    async def sales(db: AsyncSession):

        total_orders = await db.scalar(
            select(func.count(Order.id))
        )

        completed = await db.scalar(
            select(func.count(Order.id))
            .where(Order.status == OrderStatus.completed)
        )

        cancelled = await db.scalar(
            select(func.count(Order.id))
            .where(Order.status == OrderStatus.cancelled)
        )

        pending = await db.scalar(
            select(func.count(Order.id))
            .where(Order.status == OrderStatus.pending)
        )

        return SalesAnalyticsResponse(
            total_orders=total_orders or 0,
            completed_orders=completed or 0,
            cancelled_orders=cancelled or 0,
            pending_orders=pending or 0,
        )

    # ---------------------------------------------------
    # Audience Segments
    # ---------------------------------------------------

    @staticmethod
    async def audience(db: AsyncSession):

        repeat_users = await db.scalar(
            select(func.count(User.id))
            .where(User.is_active == True)
        )

        inactive_users = await db.scalar(
            select(func.count(User.id))
            .where(User.is_active == False)
        )

        return AudienceAnalyticsResponse(
            segments=[
                AudienceSegment(
                    segment="Active Users",
                    users=repeat_users or 0,
                ),
                AudienceSegment(
                    segment="Inactive Users",
                    users=inactive_users or 0,
                ),
            ]
        )

    # ---------------------------------------------------
    # Heatmap
    # ---------------------------------------------------

    @staticmethod
    async def heatmap(db: AsyncSession):

        result = await db.execute(

            select(
                OrderTracking.latitude,
                OrderTracking.longitude,
                func.count(OrderTracking.id).label("orders"),
            )
            .group_by(
                OrderTracking.latitude,
                OrderTracking.longitude,
            )

        )

        rows = result.all()

        return HeatmapResponse(

            locations=[

                HeatmapPoint(
                    latitude=row.latitude,
                    longitude=row.longitude,
                    orders=row.orders,
                )

                for row in rows

            ]

        )

    # ---------------------------------------------------
    # Dashboard
    # ---------------------------------------------------

    @staticmethod
    async def dashboard(db: AsyncSession):

        revenue = await AnalyticsService.revenue(db)

        sales = await AnalyticsService.sales(db)

        audience = await AnalyticsService.audience(db)

        heatmap = await AnalyticsService.heatmap(db)

        return AnalyticsDashboardResponse(
            revenue=revenue,
            sales=sales,
            audience=audience,
            heatmap=heatmap,
        )