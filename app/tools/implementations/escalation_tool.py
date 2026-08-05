"""
Escalation Tool Implementation.
"""

from typing import Any, Optional
from app.schemas.escalation_schema import EscalationInput
from app.services.escalation_service import EscalationService, escalation_service as default_escalation_service
from app.tools.base import BaseTool, ToolResult


class EscalationTool(BaseTool):
    """Tool for creating a human support agent handoff ticket and summary."""

    name = "escalate_to_human"
    description = "Escalate conversation to human support (for lost parcels, second exchanges, COD bank details, or user request)."
    input_schema = EscalationInput

    def __init__(self, escalation_srv: Optional[EscalationService] = None):
        self.escalation_service = escalation_srv or default_escalation_service

    def execute(self, tool_input: Any) -> ToolResult:
        """Execute human support handoff creation."""
        if isinstance(tool_input, dict):
            inp = EscalationInput.model_validate(tool_input)
        else:
            inp = tool_input

        res = self.escalation_service.create_escalation(
            customer_issue=inp.customer_issue,
            order_id=inp.order_id,
            previous_actions=inp.previous_actions,
            reason=inp.reason or "human_request",
        )

        return ToolResult(
            success=True,
            data=res.model_dump(),
            error=None,
        )
