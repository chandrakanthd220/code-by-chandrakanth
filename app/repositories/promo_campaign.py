from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
 
from app.models.promo_campaign import PromoCampaign
 
 
class PromoCampaignRepository:
 
    @staticmethod
    async def get_by_coupon(
        db: AsyncSession,
        coupon_code: str
    ):
        result = await db.execute(
            select(PromoCampaign)
            .where(
                PromoCampaign.coupon_code == coupon_code
            )
        )
 
        return result.scalar_one_or_none()
 
    @staticmethod
    async def get_by_id(
        db: AsyncSession,
        campaign_id
    ):
        result = await db.execute(
            select(PromoCampaign)
            .where(
                PromoCampaign.id == campaign_id
            )
        )
 
        return result.scalar_one_or_none()
 
    @staticmethod
    async def get_all(
        db: AsyncSession
    ):
        result = await db.execute(
            select(PromoCampaign)
            .order_by(
                PromoCampaign.created_at.desc()
            )
        )
 
        return result.scalars().all()
 
    @staticmethod
    async def create(
        db: AsyncSession,
        campaign: PromoCampaign
    ):
        db.add(campaign)
 
        await db.commit()
 
        await db.refresh(campaign)
 
        return campaign
 