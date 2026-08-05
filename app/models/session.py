"""
Session and Chat Message Domain Models.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Represents a single message in a conversation session."""

    role: str = Field(..., description="Message role: 'user', 'assistant', or 'system'")
    content: str = Field(..., description="Content text of the message")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO timestamp of message creation",
    )


class ConversationSession(BaseModel):
    """Represents the complete in-memory state of a multi-turn chat session."""

    session_id: str = Field(..., description="Unique session identifier")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO timestamp of session initialization",
    )
    updated_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO timestamp of last turn update",
    )
    messages: List[ChatMessage] = Field(default_factory=list, description="Ordered conversation turn history")
    current_order_id: Optional[str] = Field(default=None, description="Active context Order ID (e.g. TR-4521)")
    active_intent: Optional[str] = Field(default=None, description="Current detected intent")
    last_tool_executed: Optional[str] = Field(default=None, description="Identifier of last tool executed")
    workflow_state: Optional[str] = Field(default="IDLE", description="Active agent state graph node")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Extracted dynamic slot values and state data")

    def add_message(self, role: str, content: str) -> ChatMessage:
        """Add a new chat message to this session."""
        msg = ChatMessage(role=role, content=content)
        self.messages.append(msg)
        self.update_timestamp()
        return msg

    def update_timestamp(self) -> None:
        """Refresh updated_at timestamp to current UTC time."""
        self.updated_at = datetime.now(timezone.utc).isoformat()
