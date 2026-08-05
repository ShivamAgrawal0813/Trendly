"""
Tools package initialization.

Auto-registers all core agent tools in the global tool_registry.
"""

from app.tools.base import BaseTool, ToolResult
from app.tools.registry import ToolRegistry, tool_registry

# Import and register tool implementations
from app.tools.implementations.order_tool import OrderLookupTool
from app.tools.implementations.policy_tool import PolicySearchTool
from app.tools.implementations.return_tool import ReturnActionTool, ReturnEligibilityTool
from app.tools.implementations.exchange_tool import ExchangeActionTool, ExchangeEligibilityTool
from app.tools.implementations.escalation_tool import EscalationTool


def register_default_tools() -> None:
    """Register default set of agent tools."""
    tool_registry.register(OrderLookupTool())
    tool_registry.register(PolicySearchTool())
    tool_registry.register(ReturnEligibilityTool())
    tool_registry.register(ReturnActionTool())
    tool_registry.register(ExchangeEligibilityTool())
    tool_registry.register(ExchangeActionTool())
    tool_registry.register(EscalationTool())


# Execute auto-registration
register_default_tools()

__all__ = [
    "BaseTool",
    "ToolResult",
    "ToolRegistry",
    "tool_registry",
    "OrderLookupTool",
    "PolicySearchTool",
    "ReturnEligibilityTool",
    "ReturnActionTool",
    "ExchangeEligibilityTool",
    "ExchangeActionTool",
    "EscalationTool",
]
