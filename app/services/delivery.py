

 
from datetime import datetime, timedelta
 
from sqlalchemy import select, func
 
from app.models.order import Order, OrderStatus
 
from app.models.delivery import (
    DriverBonus,
    BonusOpportunity,
    DriverIncentive,
    DriverIncentiveProgress
)
 
 
async def update_incentive_progress(
    db,
    driver_id
):
    result = await db.execute(
        select(DriverIncentiveProgress).where(
            DriverIncentiveProgress.driver_id == driver_id
        )
    )
 
    progress_list = result.scalars().all()
 
    for progress in progress_list:
 
        progress.completed_orders += 1
 
        incentive = await db.get(
            DriverIncentive,
            progress.incentive_id
        )
 
        if (
            incentive
            and progress.completed_orders >= incentive.target_orders
        ):
            progress.is_completed = True
            progress.reward_earned = incentive.reward_amount
 
    await db.commit()
 
 
class BonusService:
 
    @staticmethod
    async def get_bonus_summary(
        db,
        driver_id
    ):
        today = datetime.utcnow()
        week_start = today - timedelta(days=7)
 
        result = await db.execute(
            select(
                func.coalesce(
                    func.sum(Order.delivery_fee),
                    0
                )
            ).where(
                Order.driver_id == driver_id,
                Order.status == OrderStatus.completed,
                Order.created_at >= week_start
            )
        )
 
        current_bonus = result.scalar() or 0
 
        last_week_result = await db.execute(
            select(
                func.coalesce(
                    func.sum(Order.delivery_fee),
                    0
                )
            ).where(
                Order.driver_id == driver_id,
                Order.status == OrderStatus.completed,
                Order.created_at < week_start,
                Order.created_at >= (
                    week_start - timedelta(days=7)
                )
            )
        )
 
        last_week = last_week_result.scalar() or 1
 
        change_percent = (
            (
                current_bonus - last_week
            ) / last_week
        ) * 100
 
        return {
            "current_bonus": round(current_bonus, 2),
            "potential_bonus": round(current_bonus * 1.2, 2),
            "last_week_change_percent": round(change_percent, 2),
            "surge_multiplier": 1.2,
            "loyalty_tier": "Bronze",
            "active_zone": "Unknown"
        }
 
    @staticmethod
    async def get_opportunities(
        db,
        driver_id
    ):
        result = await db.execute(
            select(BonusOpportunity).where(
                BonusOpportunity.driver_id == driver_id,
                BonusOpportunity.active == "true"
            )
        )
 
        rows = result.scalars().all()
 
        output = []
 
        for o in rows:
 
            progress = 0
 
            if (
                o.target_orders
                and o.target_orders > 0
            ):
                progress = int(
                    (
                        o.completed_orders
                        / o.target_orders
                    ) * 100
                )
 
            output.append(
                {
                    "type": o.type,
                    "title": o.title,
                    "description": o.description,
                    "reward_per_order": o.reward_per_order,
                    "target_orders": o.target_orders,
                    "completed_orders": o.completed_orders,
                    "progress_percent": progress
                }
            )
 
        return output
 
    @staticmethod
    async def get_revenue_report(
        db,
        driver_id
    ):
        today = datetime.utcnow()
 
        week_start = today - timedelta(days=7)
 
        result = await db.execute(
            select(
                func.coalesce(
                    func.sum(Order.delivery_fee),
                    0
                )
            ).where(
                Order.driver_id == driver_id,
                Order.status == OrderStatus.completed,
                Order.created_at >= week_start
            )
        )
 
        weekly = result.scalar() or 0
 
        bonus = round(
            weekly * 0.20,
            2
        )
 
        return {
            "weekly_earnings": round(
                weekly,
                2
            ),
            "bonus_earnings": bonus,
            "trend": "+12%",
            "top_day": "Saturday",
            "completed_orders": await BonusService._count_orders(
                db,
                driver_id
            )
        }
 
    @staticmethod
    async def _count_orders(
        db,
        driver_id
    ):
        result = await db.execute(
            select(
                func.count(Order.id)
            ).where(
                Order.driver_id == driver_id,
                Order.status == OrderStatus.completed
            )
        )
 
        return result.scalar() or 0
 