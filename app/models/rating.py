from sqlalchemy import UUID, Column, Integer, Float, ForeignKey
from app.config.database import Base
 
 
class Rating(Base):
 
    __tablename__ = "ratings"
 
    id = Column(Integer, primary_key=True)
 
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.id"), nullable=False)
 
    rating = Column(Float)