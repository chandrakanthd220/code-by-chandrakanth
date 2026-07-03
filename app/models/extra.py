from sqlalchemy import Column, Integer, String, Float
from app.config.database import Base


class Extra(Base):

    __tablename__ = "extras"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    price = Column(Float)