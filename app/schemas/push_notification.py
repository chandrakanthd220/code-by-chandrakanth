# app/schemas/push_notification_schema.py
 
from pydantic import BaseModel
 
 
class PushNotificationCreate(BaseModel):
    title: str
    message: str
    notification_type: str
 
 
class PushNotificationResponse(BaseModel):
    id: str
    title: str
    message: str
    notification_type: str
 
    class Config:
        from_attributes = True
 