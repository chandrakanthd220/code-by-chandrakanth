from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
 
from app.models.delivery_charge_setting import (
    DeliveryChargeSetting
)
 
 
class DeliveryChargeRepository:
 
    @staticmethod
    async def get_settings(
        db: AsyncSession
    ):
        result = await db.execute(
            select(DeliveryChargeSetting)
        )
 
        return result.scalars().first()
 
    @staticmethod
    async def create(
        db: AsyncSession,
        payload
    ):
        settings = DeliveryChargeSetting(
            base_fee=payload.base_fee,
            per_km_fee=payload.per_km_fee,
            surge_multiplier=payload.surge_multiplier
        )
 
        db.add(settings)
 
        await db.commit()
        await db.refresh(settings)
 
        return settings
 
    @staticmethod
    async def update(
        db: AsyncSession,
        settings,
        payload
    ):
        settings.base_fee = payload.base_fee
        settings.per_km_fee = payload.per_km_fee
        settings.surge_multiplier = payload.surge_multiplier
 
        await db.commit()
        await db.refresh(settings)
 
        return settings
 