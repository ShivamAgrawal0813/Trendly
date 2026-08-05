"""
Common Data Transfer Objects and Base Schemas.
"""

from typing import Any, Dict, Generic, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standard generic API response wrapper."""

    success: bool = True
    message: str = "Operation completed successfully"
    data: Optional[T] = None
    error: Optional[Dict[str, Any]] = None


class BaseMessageModel(BaseModel):
    """Base schema for conversational messages."""

    role: str = Field(..., description="Role of the sender: user, assistant, or system")
    content: str = Field(..., description="Text content of the message")
