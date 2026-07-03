# OrderTracking is defined in order.py alongside the Order model.
# This file re-exports it for compatibility with imports using order_tracking module.
from app.models.order import OrderTracking

__all__ = ["OrderTracking"]
