from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.models.audience_segment import AudienceSegment
 
 
class AudienceSegmentRepository:
 
    @staticmethod
    async def get_by_name(
        db: AsyncSession,
        name: str
    ):
        result = await db.execute(
            select(AudienceSegment)
            .where(AudienceSegment.name.ilike(name))
        )
 
        return result.scalar_one_or_none()
 
    @staticmethod
    async def get_by_id(
        db: AsyncSession,
        segment_id: UUID
    ):
        result = await db.execute(
            select(AudienceSegment)
            .where(AudienceSegment.id == segment_id)
        )
 
        return result.scalar_one_or_none()
 
    @staticmethod
    async def create(
        db: AsyncSession,
        segment: AudienceSegment
    ):
        db.add(segment)
 
        await db.commit()
 
        await db.refresh(segment)
 
        return segment
 
    @staticmethod
    async def get_all(
        db: AsyncSession
    ):
        result = await db.execute(
            select(AudienceSegment)
            .order_by(AudienceSegment.created_at.desc())
        )
 
        return result.scalars().all()
 