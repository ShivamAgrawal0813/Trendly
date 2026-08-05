"""
Router Node Module.

Provides conditional routing logic between graph nodes.
"""

from typing import Literal
from app.agents.state import AgentState
from app.core.logging import logger


def route_tools_or_response(state: AgentState) -> Literal["tool_executor", "responder"]:
    """
    Evaluate state tool_calls and determine next graph execution path.
    """
    tool_calls = state.get("tool_calls", [])
    if tool_calls and len(tool_calls) > 0:
        logger.info(f"Router routing to 'tool_executor' ({len(tool_calls)} tools to execute)")
        return "tool_executor"

    logger.info("Router routing directly to 'responder' (0 tools planned)")
    return "responder"
