
from pydantic import BaseModel
from typing import List


# ---------------- Revenue ----------------

class RevenueAnalyticsResponse(BaseModel):
    total_revenue: float
    average_order_value: float


# ---------------- Sales ----------------

class SalesAnalyticsResponse(BaseModel):
    total_orders: int
    completed_orders: int
    cancelled_orders: int
    pending_orders: int


# ---------------- Audience ----------------

class AudienceSegment(BaseModel):
    segment: str
    users: int


class AudienceAnalyticsResponse(BaseModel):
    segments: List[AudienceSegment]


# ---------------- Heatmap ----------------

class HeatmapPoint(BaseModel):
    latitude: float
    longitude: float
    orders: int


class HeatmapResponse(BaseModel):
    locations: List[HeatmapPoint]


# ---------------- Dashboard ----------------

class AnalyticsDashboardResponse(BaseModel):
    revenue: RevenueAnalyticsResponse
    sales: SalesAnalyticsResponse
    audience: AudienceAnalyticsResponse
    heatmap: HeatmapResponse

