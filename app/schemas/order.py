"""
Order API Request and Response Schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.order import OrderModel


class OrderLookupRequest(BaseModel):
    """Request schema for querying order status."""

    order_id: str = Field(..., example="TR-4521", description="Order ID to look up")


class OrderLookupResponse(BaseModel):
    """Response schema for order lookup."""

    found: bool = Field(..., description="Whether the order was located")
    order: Optional[OrderModel] = Field(default=None, description="Validated order object")
    message: Optional[str] = Field(default=None, description="Human readable message or error description")
