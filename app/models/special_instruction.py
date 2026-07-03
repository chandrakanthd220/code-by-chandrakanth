from sqlalchemy import Column, Integer, String
from app.config.database import Base


class SpecialInstruction(Base):

    __tablename__ = "special_instructions"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer)
    instruction = Column(String)