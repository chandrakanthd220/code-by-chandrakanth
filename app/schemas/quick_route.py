from pydantic import BaseModel
from typing import List, Optional


class QuickRouteStop(BaseModel):
    id: int
    name: str
    type: str   # warehouse / pickup / drop
    time: Optional[str] = None


class QuickRouteResponse(BaseModel):
    title: str = "QuickRoute"
    subtitle: str = "Optimized Path Active"

    distance_saved_km: float
    time_saved_min: int

    stops: List[QuickRouteStop]

    route_label: str = "A"
    status: str = "active"