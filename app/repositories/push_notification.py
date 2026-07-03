# app/repositories/push_notification_repository.py
 
from sqlalchemy import select
 
from app.models.push_notification import (
    PushNotification
)
 
 
class PushNotificationRepository:
 
    @staticmethod
    async def find_duplicate(
        db,
        payload
    ):
        result = await db.execute(
            select(PushNotification)
            .where(
                PushNotification.title == payload.title,
                PushNotification.message == payload.message,
                PushNotification.notification_type ==
                payload.notification_type
            )
        )
 
        return result.scalars().first()
 
    @staticmethod
    async def create(
        db,
        payload
    ):
        notification = PushNotification(
            title=payload.title,
            message=payload.message,
            notification_type=payload.notification_type
        )
 
        db.add(notification)
 
        await db.commit()
        await db.refresh(notification)
 
        return notification
 