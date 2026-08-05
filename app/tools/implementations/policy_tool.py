"""
Policy Search Tool Implementation.
"""

from typing import Any, Optional
from app.schemas.policy import PolicySearchRequest
from app.services.policy_service import PolicyService, policy_service as default_policy_service
from app.tools.base import BaseTool, ToolResult


class PolicySearchTool(BaseTool):
    """Tool for querying grounded policy document chunks from Qdrant RAG store."""

    name = "policy_search"
    description = "Search shipping, return, exchange, refund, and support policies from official trendly_policy.md."
    input_schema = PolicySearchRequest

    def __init__(self, policy_srv: Optional[PolicyService] = None):
        self.policy_service = policy_srv or default_policy_service

    def execute(self, tool_input: Any) -> ToolResult:
        """Execute policy vector search."""
        if isinstance(tool_input, dict):
            req = PolicySearchRequest.model_validate(tool_input)
        else:
            req = tool_input

        results = self.policy_service.retrieve_policy_context(
            question=req.query,
            top_k=req.top_k or 3,
        )

        return ToolResult(
            success=True,
            data={"results": results, "count": len(results)},
            error=None,
        )
