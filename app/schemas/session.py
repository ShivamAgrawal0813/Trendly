"""
Session API Response Schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.session import ChatMessage


class SessionHistoryResponse(BaseModel):
    """Schema returned by GET /api/v1/chat/history/{session_id}."""

    session_id: str = Field(..., description="Session ID")
    current_order_id: Optional[str] = Field(default=None, description="Active bound order ID in context")
    messages: List[ChatMessage] = Field(default_factory=list, description="Conversation history turns")


class SessionDeleteResponse(BaseModel):
    """Schema returned by DELETE /api/v1/chat/session/{session_id}."""

    status: str = Field(default="success", description="Status result of operation")
    message: str = Field(default="Session successfully cleared", description="Human readable description")
