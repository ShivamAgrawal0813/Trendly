"""
Return Input and Action Response Schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ReturnEligibilityInput(BaseModel):
    """Input schema for checking return eligibility."""

    order_id: str = Field(..., json_schema_extra={"example": "TR-4530"}, description="Order ID to evaluate")
    sku: Optional[str] = Field(default=None, json_schema_extra={"example": "TR-KRT-033"}, description="Item SKU")
    return_reason: Optional[str] = Field(default="change_of_mind", description="Reason for return")
    has_original_box: Optional[bool] = Field(default=True, description="Whether footwear original box is intact")


class ReturnActionInput(BaseModel):
    """Input schema for executing a return request."""

    order_id: str = Field(..., json_schema_extra={"example": "TR-4530"}, description="Order ID")
    sku: str = Field(..., json_schema_extra={"example": "TR-KRT-033"}, description="Item SKU to return")
    reason: str = Field(..., json_schema_extra={"example": "size_too_large"}, description="Return reason")


class ReturnActionResult(BaseModel):
    """Output schema of return creation action."""

    success: bool = Field(..., description="Whether return authorization was created")
    return_id: Optional[str] = Field(default=None, description="Generated Return ID (RET-XXXX)")
    message: str = Field(..., description="Action result message")
    refund_channel: Optional[str] = Field(default=None, description="Expected refund destination channel")
    deductions: int = Field(default=0, description="Deduction amount in INR")
    pickup_window: Optional[str] = Field(default=None, description="Scheduled pickup window")
    notes: List[str] = Field(default_factory=list, description="Policy and pickup notes")
