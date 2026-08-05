"""
Tools Verification API Controller Endpoint.
"""

from fastapi import APIRouter
from app.schemas.tool import ToolListResponse, ToolSummaryItem
from app.tools.registry import tool_registry

router = APIRouter(prefix="/tools", tags=["Tools Verification"])


@router.get("", response_model=ToolListResponse)
async def list_registered_tools() -> ToolListResponse:
    """
    List all registered agent tools in the ToolRegistry.
    Used for tool verification and future agent capability discovery.
    """
    raw_tools = tool_registry.list_tools()
    items = [ToolSummaryItem(name=t["name"], description=t["description"]) for t in raw_tools]
    return ToolListResponse(tools=items)
