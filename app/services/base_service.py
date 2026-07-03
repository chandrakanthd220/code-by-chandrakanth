from sqlalchemy import select

class BaseService:

    @staticmethod
    async def get_all(db, model):

        result = await db.execute(
            select(model)
        )

        return result.scalars().all()

    @staticmethod
    async def get_by_id(db, model, id):

        result = await db.execute(

            select(model).where(
                model.id == id
            )

        )

        return result.scalar_one_or_none()

    @staticmethod
    async def commit(db):

        await db.commit()