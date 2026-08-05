"""
Abstract Base Tool Framework.

Defines the contract for independent, testable agent tools.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Type
from pydantic import BaseModel, Field


class ToolResult(BaseModel):
    """Standard execution result object returned by all agent tools."""

    success: bool = Field(..., description="Whether tool execution succeeded")
    data: Dict[str, Any] = Field(default_factory=dict, description="Structured result data payload")
    error: Optional[str] = Field(default=None, description="Human readable error message if failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Execution metadata (latency, tool_name)")


class BaseTool(ABC):
    """Abstract base class for all agent tools."""

    name: str
    description: str
    input_schema: Type[BaseModel]

    @abstractmethod
    def execute(self, tool_input: Any) -> ToolResult:
        """
        Execute tool with validated input.

        Must return a ToolResult instance. Must not raise unhandled domain exceptions.
        """
        pass
