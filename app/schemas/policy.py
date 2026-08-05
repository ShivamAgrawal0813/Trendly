"""
Policy Search Request and Response Schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class PolicySearchRequest(BaseModel):
    """Request schema for policy vector search."""

    query: str = Field(..., json_schema_extra={"example": "What is the return window?"}, description="Question or query string")
    top_k: Optional[int] = Field(default=3, ge=1, le=10, description="Maximum number of context chunks to return")


class PolicySearchResultItem(BaseModel):
    """Individual policy context search result item."""

    text: str = Field(..., description="Matched policy chunk text")
    source: str = Field(default="trendly_policy.md", description="Policy document source filename")


class PolicySearchResponse(BaseModel):
    """Response schema for policy search endpoint."""

    results: List[PolicySearchResultItem] = Field(default_factory=list, description="Matching policy context chunks")
