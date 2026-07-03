# app/services/push_notification_service.py
 
from fastapi import HTTPException
 
from app.repositories.push_notification import (
    PushNotificationRepository
)
 
 
class PushNotificationService:
 
    @staticmethod
    async def send_notification(
        db,
        payload
    ):
        duplicate = await (
            PushNotificationRepository.find_duplicate(
                db,
                payload
            )
        )
 
        if duplicate:
            raise HTTPException(
                status_code=400,
                detail="Notification already exists"
            )
 
        notification = (
            await PushNotificationRepository.create(
                db,
                payload
            )
        )
 
        # firebase / websocket logic here
 
        return notification
 