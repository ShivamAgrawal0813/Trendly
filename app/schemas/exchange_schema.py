"""
Exchange Input and Action Response Schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ExchangeEligibilityInput(BaseModel):
    """Input schema for checking size exchange eligibility."""

    order_id: str = Field(..., json_schema_extra={"example": "TR-4528"}, description="Order ID")
    sku: str = Field(..., json_schema_extra={"example": "TR-SHR-009"}, description="Item SKU")
    requested_size: str = Field(..., json_schema_extra={"example": "L"}, description="Requested replacement size")
    exchange_type: Optional[str] = Field(default="size", description="Exchange type (size only)")


class ExchangeActionInput(BaseModel):
    """Input schema for executing a size exchange request."""

    order_id: str = Field(..., json_schema_extra={"example": "TR-4528"}, description="Order ID")
    sku: str = Field(..., json_schema_extra={"example": "TR-SHR-009"}, description="Item SKU")
    requested_size: str = Field(..., json_schema_extra={"example": "L"}, description="Requested replacement size")
    reason: Optional[str] = Field(default="fit_issue", description="Reason for exchange")


class ExchangeActionResult(BaseModel):
    """Output schema of size exchange execution."""

    success: bool = Field(..., description="Whether exchange authorization was created")
    exchange_id: Optional[str] = Field(default=None, description="Generated Exchange ID (EX-XXXX)")
    action_type: str = Field(..., description="Action taken: exchange_created, converted_to_refund, or refused")
    message: str = Field(..., description="Action result message")
    notes: List[str] = Field(default_factory=list, description="Additional exchange notes")
