"""
Order, Item, and Customer Data Models.

Defines Pydantic representations for dataset records from orders.json.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ItemModel(BaseModel):
    """Represents an individual item line in an order."""

    sku: str = Field(..., description="Stock Keeping Unit identifier")
    name: str = Field(..., description="Product display name")
    category: str = Field(..., description="Product category (apparel, footwear, jewellery, innerwear, accessories, etc.)")
    size: str = Field(..., description="Product size variant")
    qty: int = Field(..., ge=1, description="Purchased quantity")
    price: int = Field(..., ge=0, description="Price per unit in INR")
    final_sale: bool = Field(default=False, description="Flag indicating if item is final sale (exchange only)")
    shipped: Optional[bool] = Field(default=None, description="Partial shipping status flag")
    backorder_eta: Optional[str] = Field(default=None, description="ETA date for backordered items")


class OrderModel(BaseModel):
    """Represents a complete e-commerce customer order."""

    order_id: str = Field(..., description="Unique Order ID (TR-XXXX)")
    customer_id: str = Field(..., description="Associated Customer ID (C-XXX)")
    status: str = Field(..., description="Order status (in_transit, delivered, partially_shipped, delayed, lost_in_transit, cancelled)")
    placed_at: str = Field(..., description="ISO 8601 Timestamp of order placement")
    delivered_at: Optional[str] = Field(default=None, description="ISO 8601 Timestamp of delivery completion")
    expected_delivery: Optional[str] = Field(default=None, description="Expected delivery date YYYY-MM-DD")
    carrier: Optional[str] = Field(default=None, description="Shipping carrier name")
    tracking_number: Optional[str] = Field(default=None, description="Carrier tracking code")
    payment_method: str = Field(..., description="Payment method used")
    shipping_city: str = Field(..., description="Destination city")
    items: List[ItemModel] = Field(default_factory=list, description="Purchased items")
    total: int = Field(..., ge=0, description="Order total in INR")
    cancelled_at: Optional[str] = Field(default=None, description="Timestamp of cancellation if cancelled")
    refund_status: Optional[str] = Field(default=None, description="Status of refund processing")


class CustomerModel(BaseModel):
    """Represents customer profile data."""

    customer_id: str = Field(..., description="Unique Customer ID")
    name: str = Field(..., description="Customer full name")
    email: str = Field(..., description="Customer email address")
    phone: str = Field(..., description="Customer phone number")
