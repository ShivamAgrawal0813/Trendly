"""
Return Eligibility and Action Tool Implementations.
"""

from typing import Any, Optional
from app.core.exceptions import ValidationException
from app.rules.eligibility_engine import EligibilityEngine
from app.schemas.return_schema import ReturnActionInput, ReturnEligibilityInput
from app.services.order_service import OrderService, order_service as default_order_service
from app.services.return_service import ReturnService, return_service as default_return_service
from app.tools.base import BaseTool, ToolResult


class ReturnEligibilityTool(BaseTool):
    """Tool for calculating pure Python deterministic return eligibility."""

    name = "check_return_eligibility"
    description = "Determine if an order or item is eligible for return based on 30-day window, category, and final sale rules."
    input_schema = ReturnEligibilityInput

    def __init__(self, order_srv: Optional[OrderService] = None):
        self.order_service = order_srv or default_order_service

    def execute(self, tool_input: Any) -> ToolResult:
        """Execute return eligibility calculation."""
        if isinstance(tool_input, dict):
            inp = ReturnEligibilityInput.model_validate(tool_input)
        else:
            inp = tool_input

        try:
            order = self.order_service.lookup_order(inp.order_id)
            result = EligibilityEngine.evaluate_return_eligibility(
                order=order,
                sku=inp.sku,
                return_reason=inp.return_reason or "change_of_mind",
                has_original_box=inp.has_original_box if inp.has_original_box is not None else True,
            )
            return ToolResult(
                success=True,
                data=result.model_dump(),
                error=None,
            )
        except ValidationException as exc:
            return ToolResult(
                success=False,
                data={"eligible": False, "reason": exc.message},
                error=exc.message,
            )


class ReturnActionTool(BaseTool):
    """Tool for creating a simulated return authorization request."""

    name = "process_return"
    description = "Create a return authorization and schedule reverse pickup for an eligible item."
    input_schema = ReturnActionInput

    def __init__(self, return_srv: Optional[ReturnService] = None):
        self.return_service = return_srv or default_return_service

    def execute(self, tool_input: Any) -> ToolResult:
        """Execute return request creation."""
        if isinstance(tool_input, dict):
            inp = ReturnActionInput.model_validate(tool_input)
        else:
            inp = tool_input

        try:
            res = self.return_service.create_return(
                order_id=inp.order_id,
                sku=inp.sku,
                reason=inp.reason,
            )
            return ToolResult(
                success=res.success,
                data=res.model_dump(),
                error=None if res.success else res.message,
            )
        except ValidationException as exc:
            return ToolResult(
                success=False,
                data={},
                error=exc.message,
            )
