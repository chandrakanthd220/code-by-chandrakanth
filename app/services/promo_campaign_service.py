from fastapi import HTTPException
 
from app.models.promo_campaign import PromoCampaign
 
from app.repositories.promo_campaign import (
    PromoCampaignRepository
)
 
 
class PromoCampaignService:
 
    @staticmethod
    async def create_campaign(
        db,
        payload
    ):
 
        existing = await PromoCampaignRepository.get_by_coupon(
            db,
            payload.coupon_code
        )
 
        if existing:
            raise HTTPException(
                status_code=400,
                detail="Coupon code already exists"
            )
 
        campaign = PromoCampaign(
            campaign_name=payload.campaign_name,
            coupon_code=payload.coupon_code,
            discount_percentage=payload.discount_percentage,
            description=payload.description
        )
 
        return await PromoCampaignRepository.create(
            db,
            campaign
        )
 
    @staticmethod
    async def get_campaigns(db):
        return await PromoCampaignRepository.get_all(db)
 
    @staticmethod
    async def update_campaign(
        db,
        campaign_id,
        payload
    ):
        campaign = await PromoCampaignRepository.get_by_id(
            db,
            campaign_id
        )
 
        if not campaign:
            raise HTTPException(
                status_code=404,
                detail="Campaign not found"
            )
 
        duplicate = await PromoCampaignRepository.get_by_coupon(
            db,
            payload.coupon_code
        )
 
        if duplicate and duplicate.id != campaign.id:
            raise HTTPException(
                status_code=400,
                detail="Coupon code already exists"
            )
 
        campaign.campaign_name = payload.campaign_name
        campaign.coupon_code = payload.coupon_code
        campaign.discount_percentage = payload.discount_percentage
        campaign.description = payload.description
        campaign.is_active = payload.is_active
 
        await db.commit()
 
        await db.refresh(campaign)
 
        return campaign
 