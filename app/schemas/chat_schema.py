"""
Chat Endpoint Request and Response Schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Input schema for POST /api/v1/chat endpoint."""

    session_id: str = Field(..., json_schema_extra={"example": "sess_123"}, description="Unique session identifier")
    message: str = Field(..., json_schema_extra={"example": "Where is order TR-4530?"}, description="User chat message string")


class ChatResponse(BaseModel):
    """Response schema for POST /api/v1/chat endpoint."""

    session_id: str = Field(..., description="Session identifier")
    message: str = Field(..., description="Assistant response text message")
    tools_used: List[str] = Field(default_factory=list, description="Names of agent tools invoked during execution turn")
