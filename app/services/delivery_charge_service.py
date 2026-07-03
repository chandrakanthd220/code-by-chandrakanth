from app.repositories.delivery_charge import (
    DeliveryChargeRepository
)
 
 
class DeliveryChargeService:
 
    @staticmethod
    async def save_settings(
        db,
        payload
    ):
        settings = await DeliveryChargeRepository.get_settings(
            db
        )
 
        if settings:
            return await DeliveryChargeRepository.update(
                db,
                settings,
                payload
            )
 
        return await DeliveryChargeRepository.create(
            db,
            payload
        )
 
    @staticmethod
    async def get_settings(
        db
    ):
        settings = await DeliveryChargeRepository.get_settings(
            db
        )
 
        if not settings:
            return {
                "base_fee": 0,
                "per_km_fee": 0,
                "surge_multiplier": 1.0
            }
 
        return settings
 