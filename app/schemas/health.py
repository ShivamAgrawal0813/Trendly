"""
Health API Request/Response Schemas.
"""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Schema for /api/v1/health endpoint response."""

    status: str = Field(default="healthy", description="Current system operational status")
    version: str = Field(default="1.0.0", description="Application version")
