from fastapi import HTTPException
 
from app.models.audience_segment import AudienceSegment
from app.repositories.audience_segment import (
    AudienceSegmentRepository
)
 
 
class AudienceSegmentService:
 
    @staticmethod
    async def create_segment(
        db,
        payload
    ):
        existing = await AudienceSegmentRepository.get_by_name(
            db,
            payload.name
        )
 
        if existing:
            raise HTTPException(
                status_code=400,
                detail="Segment already exists"
            )
 
        segment = AudienceSegment(
            name=payload.name,
            description=payload.description,
            segment_type=payload.segment_type
        )
 
        return await AudienceSegmentRepository.create(
            db,
            segment
        )
 
    @staticmethod
    async def get_segments(
        db
    ):
        return await AudienceSegmentRepository.get_all(db)
 
    @staticmethod
    async def update_segment(
        db,
        segment_id,
        payload
    ):
        segment = await AudienceSegmentRepository.get_by_id(
            db,
            segment_id
        )
 
        if not segment:
            raise HTTPException(
                status_code=404,
                detail="Audience segment not found"
            )
 
        segment.name = payload.name
        segment.description = payload.description
        segment.segment_type = payload.segment_type
        segment.is_active = payload.is_active
 
        await db.commit()
        await db.refresh(segment)
 
        return segment
 