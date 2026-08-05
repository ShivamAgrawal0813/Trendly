"""
Order Lookup Tool Implementation.
"""

from typing import Any, Optional
from app.core.exceptions import ValidationException
from app.schemas.order import OrderLookupRequest
from app.services.order_service import OrderService, order_service as default_order_service
from app.tools.base import BaseTool, ToolResult


class OrderLookupTool(BaseTool):
    """Tool for retrieving validated e-commerce order details."""

    name = "order_lookup"
    description = "Look up order status, items, carrier tracking, and fulfillment details by Order ID (TR-XXXX)."
    input_schema = OrderLookupRequest

    def __init__(self, order_srv: Optional[OrderService] = None):
        self.order_service = order_srv or default_order_service

    def execute(self, tool_input: Any) -> ToolResult:
        """Execute order status lookup."""
        if isinstance(tool_input, dict):
            req = OrderLookupRequest.model_validate(tool_input)
        else:
            req = tool_input

        try:
            order = self.order_service.lookup_order(req.order_id)
            return ToolResult(
                success=True,
                data={"order": order.model_dump()},
                error=None,
            )
        except ValidationException as exc:
            return ToolResult(
                success=False,
                data={},
                error=exc.message,
            )
