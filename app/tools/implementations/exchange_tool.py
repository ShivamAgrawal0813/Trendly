"""
Exchange Eligibility and Action Tool Implementations.
"""

from typing import Any, Optional
from app.core.exceptions import ValidationException
from app.rules.eligibility_engine import EligibilityEngine
from app.schemas.exchange_schema import ExchangeActionInput, ExchangeEligibilityInput
from app.services.exchange_service import ExchangeService, exchange_service as default_exchange_service
from app.services.order_service import OrderService, order_service as default_order_service
from app.tools.base import BaseTool, ToolResult


class ExchangeEligibilityTool(BaseTool):
    """Tool for checking size exchange eligibility."""

    name = "check_exchange_eligibility"
    description = "Determine if an item qualifies for a size exchange (30-day window, returnable category, size-only rule)."
    input_schema = ExchangeEligibilityInput

    def __init__(self, order_srv: Optional[OrderService] = None):
        self.order_service = order_srv or default_order_service

    def execute(self, tool_input: Any) -> ToolResult:
        """Execute size exchange eligibility evaluation."""
        if isinstance(tool_input, dict):
            inp = ExchangeEligibilityInput.model_validate(tool_input)
        else:
            inp = tool_input

        try:
            order = self.order_service.lookup_order(inp.order_id)
            result = EligibilityEngine.evaluate_exchange_eligibility(
                order=order,
                sku=inp.sku,
                requested_size=inp.requested_size,
                exchange_type=inp.exchange_type or "size",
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


class ExchangeActionTool(BaseTool):
    """Tool for creating a size exchange authorization request."""

    name = "process_exchange"
    description = "Execute a size exchange request for an eligible order item."
    input_schema = ExchangeActionInput

    def __init__(self, exchange_srv: Optional[ExchangeService] = None):
        self.exchange_service = exchange_srv or default_exchange_service

    def execute(self, tool_input: Any) -> ToolResult:
        """Execute size exchange request creation."""
        if isinstance(tool_input, dict):
            inp = ExchangeActionInput.model_validate(tool_input)
        else:
            inp = tool_input

        try:
            res = self.exchange_service.create_exchange(
                order_id=inp.order_id,
                sku=inp.sku,
                requested_size=inp.requested_size,
                reason=inp.reason or "fit_issue",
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
