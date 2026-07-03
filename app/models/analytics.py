from sqlalchemy import Column, Integer, Float, ForeignKey
 
from app.config.database import Base
 
 
class CampaignAnalytics(Base):
    __tablename__ = "campaign_analytics"
    __table_args__ = {'extend_existing': True}
 
    id = Column(Integer, primary_key=True, index=True)
 
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
 
    impressions = Column(Integer, default=0)
 
    clicks = Column(Integer, default=0)
 
    orders = Column(Integer, default=0)
 
    revenue = Column(Float, default=0)