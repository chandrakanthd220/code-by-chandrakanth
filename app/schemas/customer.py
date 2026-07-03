from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CustomerResponse(BaseModel):

    id: UUID

    full_name: str | None = None

    email: str

    phone: str | None = None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CustomerBlockRequest(BaseModel):

    user_id: UUID


class MessageResponse(BaseModel):

    message: str