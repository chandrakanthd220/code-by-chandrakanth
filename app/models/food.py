from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean
)

from app.config.database import Base


class Food(Base):

    __tablename__ = "foods"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True)
    name = Column(String)
    image = Column(String)
    description = Column(String)
    category = Column(String)
    cuisine = Column(String)
    price = Column(Float, nullable=False, default=0.0)  
    rating = Column(Float)
    preparation_time = Column(String)
    tags = Column(String)
    is_recommended = Column(Boolean, default=True) 
    