"""
Escalation Input and Action Response Schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class EscalationInput(BaseModel):
    """Input schema for creating a human agent escalation ticket."""

    customer_issue: str = Field(..., json_schema_extra={"example": "Parcel lost in transit"}, description="Customer reported issue description")
    order_id: Optional[str] = Field(default=None, json_schema_extra={"example": "TR-4526"}, description="Associated Order ID if applicable")
    reason: Optional[str] = Field(default="human_request", description="Trigger reason (lost_parcel, second_exchange, cod_refund, customer_requested)")
    previous_actions: List[str] = Field(default_factory=list, description="Actions previously attempted in conversation")


class EscalationResult(BaseModel):
    """Output schema of human agent escalation ticket creation."""

    ticket_id: str = Field(..., description="Generated Support Ticket ID (SUP-XXXX)")
    summary: str = Field(..., description="Structured multi-section summary for human support agent")
    reason: str = Field(..., description="Escalation trigger reason")
    status: str = Field(default="escalated", description="Session state status")
    support_hours: str = Field(default="9:00 AM – 9:00 PM IST, 7 days a week", description="Operating support hours")
