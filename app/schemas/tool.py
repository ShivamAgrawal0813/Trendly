"""
Tool Schemas and Summary DTOs.
"""

from typing import List
from pydantic import BaseModel, Field


class ToolSummaryItem(BaseModel):
    """Registered tool summary object."""

    name: str = Field(..., description="Tool identifier name")
    description: str = Field(..., description="Human readable tool capability description")


class ToolListResponse(BaseModel):
    """Response schema for GET /api/v1/tools endpoint."""

    tools: List[ToolSummaryItem] = Field(default_factory=list, description="List of registered tools")
