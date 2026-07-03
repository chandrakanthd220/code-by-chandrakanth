from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class CustomerService:

    @staticmethod
    async def get_customers(
        db: AsyncSession
    ):
        result = await db.execute(
            select(User)
            .order_by(User.created_at.desc())
        )

        return result.scalars().all()

    @staticmethod
    async def get_customer(
        user_id: UUID,
        db: AsyncSession
    ):
        result = await db.execute(
            select(User).where(User.id == user_id)
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return user

    @staticmethod
    async def block_customer(
        user_id: UUID,
        db: AsyncSession
    ):
        result = await db.execute(
            select(User).where(User.id == user_id)
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        # Make sure your User model has this column
        user.is_blocked = True

        await db.commit()
        await db.refresh(user)

        return {
            "message": "Customer blocked successfully"
        }